import unittest

from advisor import consult
from engine import infer


class ConsultationTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(brand="unknown", fuel_system="unknown", fuel_mark="unknown", hazard="no",
                         kill_switch="unknown", terminals="unknown",
                         battery_test="unknown", wet_exposure="unknown")

    def check(self, **facts):
        return consult({**self.base, **facts})

    def test_unknown_model_and_electric_clicking(self):
        result = self.check(starter="electric", symptom="click", clicks="rapid",
                            lights="unknown", storage="yes")
        self.assertEqual(result["facts"]["fuel_system"], "unknown")
        self.assertEqual(result["coverage"], [2, 7])
        self.assertEqual(result["results"][0]["points"], 4)
        self.assertEqual(len(result["results"]), 3)
        self.assertEqual(result["trace"][0]["id"], "R01")
        self.assertEqual(sum(item["likelihood"] for item in result["results"]), 100)
        self.assertGreaterEqual(result["results"][0]["likelihood"], result["results"][1]["likelihood"])

    def test_configuration_determines_followup(self):
        answers = dict(brand="Yamaha", year="2017", match="yes", hazard="no",
                       starter="electric", symptom="crank", fuel="present")
        for model, question in [("fzv2", "efi_lamp"), ("ray115", "cold")]:
            with self.subTest(model=model):
                self.assertEqual(consult(dict(answers, model=model))["question"]["id"], question)
        self.assertEqual(consult(dict(answers, model="fzv2", match="no"))["question"]["id"], "fuel_system")

    def test_revised_symptom_discards_obsolete_evidence(self):
        result = self.check(starter="electric", symptom="crank", clicks="rapid",
                            lights="dim", storage="yes", fuel="low")
        self.assertEqual(result["results"][0]["label"], "Low fuel")
        self.assertFalse(any(step["conclusion"] == "battery" for step in result["trace"]))

    def test_kick_start_no_rotation(self):
        self.assertEqual(self.check(starter="kick", symptom="silent")["question"]["id"], "kick_feel")
        result = self.check(starter="kick", symptom="silent", kick_feel="stuck")
        self.assertEqual(result["results"][0]["likelihood"], 100)
        self.assertEqual([step["id"] for step in result["trace"]], ["R16", "R17", "R18"])

    def test_unknown_start_method_does_not_force_a_result(self):
        self.assertEqual(self.check(starter="unknown", symptom="silent")["question"]["id"], "lights")
        weak = self.check(starter="unknown", symptom="silent", lights="dim")
        none = self.check(starter="unknown", symptom="silent", lights="unknown")
        self.assertEqual(weak["results"][0]["likelihood"], 100)
        self.assertEqual(none["results"], [])

    def test_known_electric_variant_when_rider_is_unsure(self):
        result = consult(dict(brand="Yamaha", model="fzv2", year="2017", match="yes", hazard="no",
                              starter="unknown", symptom="click"))
        self.assertEqual(result["question"]["id"], "clicks")

    def test_scope_stop_and_input_validation(self):
        self.assertEqual(self.check(hazard="yes")["results"], [])
        self.assertEqual(self.check(fuel_system="electric")["question"]["id"], "ev_symptom")
        with self.assertRaises(ValueError):
            consult({"brand": "invalid"})


class EngineTests(unittest.TestCase):
    def test_agenda_chains_and_counts_each_evidence_group_once(self):
        rules = [
            ("B", 20, {"path": "yes"}, "battery", "lights", 1, "base", None),
            ("C", 20, {"path": "yes", "lights": "dim"}, "battery", "lights", 3, "dim", None),
            ("A", 90, {"cranks": "no"}, "path", None, 0, "path", None),
        ]
        answers = {"cranks": "no", "lights": "dim"}
        facts, scores, trace = infer(answers, rules)
        self.assertEqual(facts["path"], "yes")
        self.assertNotIn("path", answers)
        self.assertEqual(scores, {"battery": {"lights": 3}})
        self.assertEqual([step["id"] for step in trace], ["A", "B", "C"])
        self.assertEqual(trace[1]["alternatives"], ["C"])


if __name__ == "__main__":
    unittest.main()
