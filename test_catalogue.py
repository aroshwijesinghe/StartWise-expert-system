import unittest
from advisor import consult, catalogue
from catalogue import table_rows


def complete(selected):
    """Answer one question at a time, as the browser does; unknown is never a default fact."""
    answers, seen = {}, []
    for _ in range(40):
        result = consult(answers)
        if result["status"] == "result":
            return result, seen
        q = result["question"]
        if q["id"] in seen:
            raise AssertionError("Question loop: " + q["id"])
        seen.append(q["id"])
        answers = {**result["answers"], q["id"]: selected.get(q["id"], "unknown")}
    raise AssertionError("Consultation did not finish")


class CatalogueFlowTests(unittest.TestCase):
    def test_import_preserves_all_rows_and_ambiguous_fuels(self):
        rows = list(table_rows())
        self.assertEqual(len(rows), 250)
        self.assertEqual(len({r["id"] for r in rows}), 250)
        self.assertEqual(len(catalogue("Hero Honda")), 5)
        self.assertEqual(catalogue("Bajaj")["bajaj-ct100-es"]["fuels"], ["carb", "efi"])
        self.assertEqual(catalogue("Bajaj")["bajaj-pulsar-125-bs6"]["fuels"], ["carb", "efi"])

    def test_exact_year_reuses_fuel_but_unknown_or_conflict_asks(self):
        selected = dict(brand="Yamaha", model="yamaha-fz-v2", year="2017", match="yes", hazard="no", starter="electric", symptom="crank")
        result, seen = complete(selected)
        self.assertNotIn("fuel_system", seen)
        self.assertIn("efi_lamp", seen)
        self.assertNotIn("cold", seen)
        self.assertEqual(result["facts"]["fuel_basis"], "catalogue")
        for year in ["unknown", "other"]:
            _, seen = complete(dict(selected, year=year))
            self.assertIn("fuel_system", seen)
        with self.assertRaises(ValueError):
            consult(dict(selected, year="2000"))

    def test_ambiguous_bajaj_asks_fuel(self):
        result, seen = complete(dict(brand="Bajaj", model="bajaj-ct100-es", year="2021", match="yes", fuel_system="carb", hazard="no", starter="kick", symptom="crank"))
        self.assertIn("fuel_system", seen)
        self.assertIn("cold", seen)
        self.assertNotIn("efi_lamp", seen)

    def test_all_unknown_terminates_without_invented_facts(self):
        result, seen = complete({})
        self.assertEqual(result["facts"]["fuel_system"], "unknown")
        self.assertEqual(result["results"], [])
        self.assertGreater(len(result["unknowns"]), 3)

    def test_carburettor_washing_and_explanations(self):
        result, seen = complete(dict(brand="Honda", model="honda-dio-110-bs3-bs4", year="2018", match="yes", hazard="no", starter="electric", symptom="wet", wet_symptom="crank", wet_timing="yes", fuel="present"))
        self.assertNotIn("fuel_system", seen)
        self.assertIn("cold", seen)
        self.assertNotIn("efi_lamp", seen)
        moisture = next(r for r in result["results"] if r["id"] == "moisture")
        self.assertGreaterEqual(moisture["likelihood"], 1)
        self.assertEqual(sum(item["likelihood"] for item in result["results"]), 100)
        self.assertEqual(moisture["why"][0]["id"], "R29")
        self.assertGreater(len(result["results"]), 1)
        self.assertTrue(all(r["verification"] and r["why"] for r in result["results"]))

    def test_wet_timing_is_not_a_guaranteed_plug_diagnosis(self):
        for timing in ["no", "unknown"]:
            result, _ = complete(dict(fuel_system="efi", hazard="no", starter="electric", symptom="crank", wet_exposure="rain", wet_timing=timing))
            self.assertNotIn("moisture", [r["id"] for r in result["results"]])

    def test_electric_never_asks_petrol_questions(self):
        result, seen = complete(dict(brand="TVS", model="tvs-iqube", year="2024", match="yes", hazard="no", ev_symptom="not_ready", ev_charge="low", ev_warning="yes"))
        self.assertFalse(set(seen) & {"fuel", "efi_lamp", "cold", "starter", "wet_exposure"})
        self.assertEqual(sum(item["likelihood"] for item in result["results"]), 100)
        self.assertGreaterEqual(result["results"][0]["likelihood"], result["results"][1]["likelihood"])
        self.assertEqual({r["id"] for r in result["results"]}, {"ev_charge", "ev_electrical"})

    def test_ranked_assumptions_include_relative_likelihood(self):
        result, _ = complete(dict(hazard="no", starter="kick", symptom="silent", kick_feel="stuck"))
        self.assertGreaterEqual(len(result["results"]), 1)
        self.assertEqual(result["results"][0]["rank"], 1)
        self.assertTrue(result["results"][0]["leading"])
        self.assertIn("likelihood", result["results"][0])
        self.assertEqual(sum(item["likelihood"] for item in result["results"]), 100)

    def test_every_catalogue_selection_reaches_result(self):
        for row in table_rows():
            with self.subTest(model=row["id"]):
                result, _ = complete(dict(brand=row["brand"], model=row["id"], year=str(row["year_from"]), match="yes", hazard="no"))
                self.assertEqual(result["status"], "result")
