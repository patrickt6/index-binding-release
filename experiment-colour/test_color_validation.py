import json
import ast
from pathlib import Path

import pytest
import torch

from color_validation import parse_answer, fit_directions, steering_hook, summarize


@pytest.mark.parametrize("text,expected", [
    ("Option B", "B"), ("The red shape is in Picture A.", "A"),
    ("B. The blue shape is on the right.", "B"), ("A", "A"),
    ("Option A or Option B", None), ("The shape is red.", None),
    ("Option A or B.", None), ("Which picture has red? Option A or B.", None),
    ("The answer is B.", "B"),
    ("The image a red circle appears in is on the left.", None),
    ("A. Actually, Option B.", None),
])
def test_answer_parser(text, expected):
    assert parse_answer(text) == expected


def test_balanced_fit_cancels_letter_and_recovers_color():
    records = []
    states = []
    color = torch.tensor([3., 0., 0.])
    letter = torch.tensor([0., 7., 0.])
    for pair in range(3):
        for order in [(0, 1), (1, 0)]:
            for query in ["red", "blue"]:
                target = "A" if (query == "red") == (order == (0, 1)) else "B"
                records.append({"pair_id": str(pair), "order": list(order),
                                "query_attribute": query, "target": target})
                states.append((color if query == "red" else -color)
                              + (letter if target == "A" else -letter))
    fitted = fit_directions(records, {29: torch.stack(states)})
    assert torch.equal(fitted["balanced"][29], 2 * color)
    assert torch.equal(fitted["letter"][29], 2 * letter)
    with pytest.raises(ValueError, match="balance"):
        fit_directions(records[:-1], {29: torch.stack(states[:-1])})


def test_steering_changes_all_batch_rows_only_during_prefill():
    layer = torch.nn.Identity()
    x = torch.zeros(3, 5, 2)
    with steering_hook(layer, torch.tensor([1., 2.]), .5, 5):
        y = layer(x)
        assert torch.equal(y[:, -1], torch.tensor([[.5, 1.]]).expand(3, -1))
        assert y[:, :-1].count_nonzero() == 0
        assert layer(torch.zeros(3, 1, 2)).count_nonzero() == 0
    assert layer(x).count_nonzero() == 0
    assert not layer._forward_hooks


def test_primary_accuracy_uses_generated_answer_and_counts_unparsed():
    rows = [{"target": "B", "generated_answer": "B", "legacy_forced_answer": "A"},
            {"target": "A", "generated_answer": None, "legacy_forced_answer": "A"}]
    result = summarize(rows)
    assert result["generated_accuracy"] == .5
    assert result["parsed"] == 1
    assert result["n"] == 2


@pytest.mark.parametrize("eos", [3, [3, 5]])
def test_generation_scores_the_completed_response_not_the_first_AB_logits(monkeypatch, eos):
    from types import SimpleNamespace
    import color_validation as cv

    class Tokenizer:
        def encode(self, text, **kwargs):
            return [{"A": 0, "B": 1}[text]]

        def decode(self, tokens, **kwargs):
            return " ".join({0: "A", 1: "B", 2: "Option"}[int(i)] for i in tokens if int(i) != 3)

    class Model:
        generation_config = SimpleNamespace(eos_token_id=eos)

        def generate(self, **kwargs):
            assert kwargs["do_sample"] is False
            assert kwargs["output_logits"] is True
            return SimpleNamespace(
                sequences=torch.tensor([[4, 4, 2, 1, 3], [4, 4, 2, 0, 3], [4, 4, 2, 0, 2]]),
                logits=(torch.tensor([[6., 3., 10.]] * 3),))

    monkeypatch.setattr(cv, "encode_batch", lambda *args: {"input_ids": torch.ones(3, 2)})
    rows = cv.score_generated_batch(Model(), SimpleNamespace(tokenizer=Tokenizer()),
                                    [{"target": "B"}, {"target": "A"}, {"target": "A"}])
    assert [r["generated_answer"] for r in rows] == ["B", "A", None]
    assert [r["generation_complete"] for r in rows] == [True, True, False]
    assert rows[2]["generated_response"] == "Option A Option"
    assert [r["legacy_forced_answer"] for r in rows] == ["A", "A", "A"]
    assert summarize(rows)["generated_accuracy"] == pytest.approx(2 / 3)


def test_prepare_rejects_identical_images_across_fit_and_test(tmp_path):
    from color_validation import prepare

    (tmp_path / "metadata").mkdir()
    images = tmp_path / "images"
    images.mkdir()
    pairs = []
    for i in range(2):
        for suffix in "ab":
            (images / f"{i}_{suffix}.png").write_bytes(b"same image")
        pairs.append({"pair_id": str(i), "color_a": "red", "color_b": "blue",
                      "image_a": f"{i}_a.png", "image_b": f"{i}_b.png"})
    (tmp_path / "balanced_120_manifest.json").write_text("[]")
    (tmp_path / "metadata/all.jsonl").write_text("\n".join(map(json.dumps, pairs)))
    with pytest.raises(ValueError, match="shared"):
        prepare(tmp_path, images, tmp_path / "out", 1, 1)


def test_notebook_does_not_reuse_legacy_checkpoint():
    notebook = json.loads((Path(__file__).parent / "notebooks/pipeline.ipynb").read_text())
    for index in [43, 45]:
        source = "".join(notebook["cells"][index]["source"])
        assert "score_generated_batch" in source
        assert "generated_readout_v2" in source
    source = "".join(notebook["cells"][82]["source"])
    assert 'accuracy=("correct", "mean")' in source
    assert 'base["correct_norm"].mean()' not in source


def test_steering_notebook_uses_v2_paths_and_saves_generated_fields(tmp_path):
    notebook = json.loads((Path(__file__).parent / "notebooks/steering.ipynb").read_text())
    for index, variable in [(39, "SHAPE_RESULTS_DIR"), (54, "COUNTERBALANCE_DIR")]:
        tree = ast.parse("".join(notebook["cells"][index]["source"]))
        assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == "OUTPUT_DIR" for t in n.targets))
        expected = tmp_path / variable
        actual = eval(compile(ast.Expression(assignment.value), "notebook", "eval"), {variable: expected})
        assert actual == expected
    tree = ast.parse("".join(notebook["cells"][62]["source"]))
    append = next(n for n in ast.walk(tree) if isinstance(n, ast.Expr)
                  and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute)
                  and isinstance(n.value.func.value, ast.Name)
                  and n.value.func.value.id == "query_results" and n.value.func.attr == "append")
    result = {"generated_answer": "B", "generated_response": "Option B",
              "primary_readout": "generated_answer", "a_logit": 5., "b_logit": 1., "gap": 4.}
    scope = {"result": result, "query_results": [],
             "row": {"query_color": "red", "target": "B", "prompt": "question"}}
    exec(compile(ast.Module(body=[append], type_ignores=[]), "notebook", "exec"), scope)
    assert scope["query_results"][0]["generated_answer"] == "B"
    assert scope["query_results"][0]["primary_readout"] == "generated_answer"
