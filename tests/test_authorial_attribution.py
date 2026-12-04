"""A language edit must not add unsupported task-level authorship."""
import json
from pathlib import Path
import unittest

class AttributionPreservationTests(unittest.TestCase):
    def test_arduino_subtask_actors_remain_unspecified_as_in_original(self):
        data=json.loads((Path(__file__).resolve().parents[1]/'src/data/portfolio-archive.json').read_text())
        project=next(p for p in data['projects'] if p['id']=='vehicle-safety-system-using-arduino-mini')
        paragraph=project['paragraphs'][0]
        self.assertNotIn('I programmed the Arduino Mini',paragraph)
        self.assertNotIn('I designed an Emergency First Responder application',paragraph)
        self.assertIn('The Arduino Mini was programmed to read these input (i/p) values and respond according to the algorithm.',paragraph)
        self.assertIn('An Emergency First Responder application was designed to receive the information via Bluetooth.',paragraph)

if __name__=='__main__':unittest.main()
