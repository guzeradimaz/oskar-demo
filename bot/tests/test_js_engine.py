"""public/shared/engine.js (эмуляторы бота и директа) считает и разбирает вопросы так же, как бот."""
import itertools
import json
import shutil
import subprocess

import pytest

from oskar_bot import engine

from .conftest import BOT

ENGINE = BOT.parent / "public" / "shared" / "engine.js"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node не установлен")

QUESTIONS = ["Где вы находитесь?", "как добраться", "сколько держится гель-лак", "хочу такой, сколько будет?",
             "сколько стоит маникюр", "прайс", "позовите мастера", "Добрый день", "абырвалг", "телефон",
             "есть окошко на субботу?", "ул. Короля", "отслоилось покрытие", "привет, сколько стоит френч?"]


def node(expr: str):
    js = (f"const E=require({json.dumps(str(ENGINE))});"
          f"const D={{config:require({json.dumps(str(BOT / 'config.json'))}),faq:require({json.dumps(str(BOT / 'faq.json'))})}};"
          f"console.log(JSON.stringify({expr}))")
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def test_analyze_matches(cfg):
    js = node(f"{json.dumps(QUESTIONS, ensure_ascii=False)}.map(q=>E.analyze(D,q))")
    assert js == [engine.analyze(cfg, q).as_dict() for q in QUESTIONS]


def test_estimate_matches_for_all_combinations(cfg):
    c = cfg.calc
    combos = []
    for ln, co, d, n in itertools.product(c["length"], c["coating"], c["design"], c["nails_options"]):
        combos.append({"length": ln["id"], "coating": co["id"], "designs": [{"id": d["id"], "nails": n}]})
    combos.append({"length": "medium", "coating": "gel", "designs": [{"id": "french", "nails": 10}, {"id": "rhinestones", "nails": 2}]})
    js = node(f"{json.dumps(combos)}.map(p=>E.estimate(D,E.cleanParams(D,p)))")
    assert js == [engine.estimate(cfg, engine.clean_params(cfg, p)).as_dict() for p in combos]
