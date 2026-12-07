"""Survey validation and full-model regression checks. Run with unittest."""
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd
import lvreadiness_survey as survey


class SurveyTests(unittest.TestCase):
    def setUp(self):
        self.questions = survey.load_questions()
        self.session = survey.new_session(self.questions)
        self.session['settings'] = dict(phase='CDR', n_test='3', k_fail='1', q_req='0.5')
        self.session['raters'] = [dict(id='R01', answers={q['id']: '3' for q in self.questions})]

    def test_exact_workbook_questions_and_rubrics(self):
        self.assertEqual(len(self.questions), 30)
        workbook = survey.load_workbook(survey.DEFINITIONS, read_only=True, data_only=True)
        try:
            for q in self.questions:
                sheet = workbook[q['sheet']]
                self.assertEqual(q['indicator'], sheet.cell(q['overview_row'], 2).value)
                guide = sheet.cell(q['guiding_row'], 2).value.partition(':')[2].strip()
                guide = guide or sheet.cell(q['guiding_row'], 3).value
                self.assertEqual(q['detailed_question'], guide)
                self.assertIn(q['question'], (guide, sheet.cell(q['overview_row'], 3).value))
                self.assertEqual(len(q['rubric']), 5)
        finally:
            workbook.close()

    def test_multi_rater_roundtrip_and_unable(self):
        self.session['raters'].append(dict(id='R02', answers={q['id']: '2' for q in self.questions}))
        self.session['raters'][0]['answers'][self.questions[0]['id']] = survey.UNABLE
        table = survey.survey_table(self.session, self.questions)
        self.assertEqual(len(table), 60)
        self.assertEqual(table.iloc[0]['Z'], '')
        self.assertEqual(table.iloc[0]['Status'], survey.UNABLE)
        self.assertEqual(table['RaterID'].nunique(), 2)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'draft.json'
            survey.save_session(path, self.session)
            loaded = json.loads(path.read_text(encoding='utf-8'))
            pd.testing.assert_frame_equal(table, survey.survey_table(loaded, self.questions))

    def test_missing_score_and_category_coverage(self):
        answers = self.session['raters'][0]['answers']
        answers[self.questions[0]['id']] = ''
        with self.assertRaisesRegex(ValueError, 'answer Concept'):
            survey.survey_table(self.session, self.questions)
        for q in self.questions[:2]:
            answers[q['id']] = survey.UNABLE
        with self.assertRaisesRegex(ValueError, 'at least one scored T'):
            survey.survey_table(self.session, self.questions)

    def test_invalid_settings_scores_duplicates_and_changed_questionnaire(self):
        for key, value in [('phase', 'UNKNOWN'), ('n_test', '-1'), ('n_test', '2.5'), ('k_fail', '4'), ('q_req', 'nan'), ('q_req', '1.1')]:
            candidate = copy.deepcopy(self.session)
            candidate['settings'][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                survey.survey_table(candidate, self.questions)
        candidate = copy.deepcopy(self.session)
        candidate['raters'][0]['answers'][self.questions[0]['id']] = '5'
        with self.assertRaises(ValueError):
            survey.survey_table(candidate, self.questions)
        candidate = copy.deepcopy(self.session)
        candidate['raters'].append(copy.deepcopy(candidate['raters'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            survey.survey_table(candidate, self.questions)
        candidate = copy.deepcopy(self.session)
        candidate['questionnaire'][0]['question'] = 'Changed question'
        with self.assertRaisesRegex(ValueError, 'differs'):
            survey.survey_table(candidate, self.questions)

    def test_draft_can_be_incomplete(self):
        survey.validate_session(survey.new_session(self.questions), self.questions, complete=False)

    def test_full_survey_run(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            result = survey.run_model(survey.survey_table(self.session, self.questions), self.session, directory)
            self.assertEqual(len(list((result / 'figures').glob('*.png'))), 12)
            self.assertEqual(len(list((result / 'figures').glob('*.svg'))), 12)
            info = pd.read_excel(result / 'results.xlsx', sheet_name='RunInfo').iloc[0]
            self.assertEqual(info['NInputRows'], 30)
            self.assertEqual(info['NProfiles'], 7)
            self.assertTrue((result / 'survey_responses.json').is_file())
            self.assertEqual(len(pd.read_csv(result / 'survey_model_input.csv')), 30)

    def test_copied_model_matches_original(self):
        original = survey.BASE_DIR / 'lvreadiness.py'
        table = pd.read_excel(survey.BASE_DIR / 'Inputs_sheet.xlsx', sheet_name='MATLAB_Input', dtype=object, keep_default_na=False)
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            baseline_root = Path(directory) / 'baseline'
            source = original.read_text(encoding='utf-8').replace('output_root = script_dir / "outputs"', 'output_root = baseline_output')
            namespace = dict(__file__=str(original), __name__='regression_baseline', baseline_output=baseline_root)
            exec(compile(source, str(original), 'exec'), namespace)
            result = survey.run_model(table, self.session, Path(directory) / 'survey')
            for sheet in ('RaterParameters', 'PoolSummary', 'NodeSummary', 'PoolingComparison'):
                expected = pd.read_excel(namespace['run_dir'] / 'results.xlsx', sheet_name=sheet)
                actual = pd.read_excel(result / 'results.xlsx', sheet_name=sheet)
                pd.testing.assert_frame_equal(expected, actual, check_exact=True)


if __name__ == '__main__':
    unittest.main()
