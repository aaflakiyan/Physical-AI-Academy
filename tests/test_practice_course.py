"""Ensure the accelerated practice route stays accurate and runs without physics."""
from html.parser import HTMLParser
import json
from pathlib import Path
from fastapi.testclient import TestClient
from physical_ai_lab.app import app

ROOT=Path(__file__).resolve().parents[1]
class Tags(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.refs=[]
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if "id" in attrs:self.ids.add(attrs["id"])
        if tag=="a" and "href" in attrs:self.refs.append(attrs["href"])

def test_practice_is_served_without_mujoco_initialisation():
    result=TestClient(app).get("/practice")
    assert result.status_code==200
    parser=Tags();parser.feed(result.text)
    assert {"curriculum","lesson","questions","summary","reset","next","previous"} <= parser.ids

def test_practice_has_twenty_eight_distinct_answerable_questions():
    source=(ROOT/"physical_ai_lab/web/practice.html").read_text(encoding="utf8")
    data=json.loads(source.split('<script id="curriculum" type="application/json">',1)[1].split("</script>",1)[0])
    assert len(data)==14
    assert [lab["n"] for lab in data]==list(range(1,15))
    stems=[]
    for lab in data:
        assert len(lab["questions"])==2
        assert "physical-ai" in lab["command"] or "checkpoint_audit" in lab["command"]
        for stem,answer,options,correct,explanation in lab["questions"]:
            assert len(options)==3 and 0<=correct<3
            assert options[correct]==answer
            assert explanation and len(set(options))==3
            stems.append(stem)
    assert len(stems)==len(set(stems))==28

def test_learning_portal_and_readme_discover_practice():
    page=TestClient(app).get("/learn")
    assert page.status_code==200 and 'href="/practice"' in page.text
    assert "LEARN_IN_90_MINUTES.md" in (ROOT/"README.md").read_text(encoding="utf8")
