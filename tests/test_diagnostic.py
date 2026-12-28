import os
import unittest

from crossref.diagnostic import (
    DiagnosticRecord,
    batch_status,
    describe_records,
    diagnostic_records,
    has_added_doi,
    parse_diagnostic,
)


FIXTURES_DIR = os.path.join(os.path.dirname(__file__), 'fixtures')


def record(status, message='', doi='10.1590/a'):
    return DiagnosticRecord(doi, status, [message])


class DiagnosticTest(unittest.TestCase):

    def test_reads_every_record_of_the_orcid_failure(self):
        path = os.path.join(FIXTURES_DIR, 'diagnostic_invalid_orcid.xml')
        with open(path, 'rb') as fixture:
            diagnostic = parse_diagnostic(fixture.read())

        records = diagnostic_records(diagnostic)

        self.assertEqual('completed', diagnostic.get('status'))
        self.assertEqual(3, len(records))
        self.assertEqual('failure', batch_status(records))
        self.assertIn('has invalid checksum', records[0].messages[0])
        self.assertEqual(
            'Submission 1,782,523,710 has no DOI records',
            describe_records(records).splitlines()[-1])

    def test_keeps_every_message_of_a_record(self):
        diagnostic = parse_diagnostic(
            '<doi_batch_diagnostic status="completed">'
            '<record_diagnostic status="Success"><doi>10.1590/a</doi>'
            '<msg>Successfully updated</msg><msg>Relations processed: 1</msg>'
            '</record_diagnostic></doi_batch_diagnostic>')

        records = diagnostic_records(diagnostic)

        self.assertEqual(
            [DiagnosticRecord('10.1590/a', 'success', [
                'Successfully updated', 'Relations processed: 1'])],
            records)
        self.assertEqual(
            '10.1590/a: Successfully updated; Relations processed: 1',
            describe_records(records))

    def test_batch_status_is_the_most_severe(self):
        self.assertEqual('failure', batch_status(
            [record('success'), record('warning'), record('failure')]))
        self.assertEqual('warning', batch_status(
            [record('success'), record('warning')]))
        self.assertEqual('success', batch_status(
            [record('success'), record('success')]))

    def test_batch_without_records_is_never_success(self):
        with self.assertRaises(ValueError):
            batch_status([])

    def test_has_added_doi(self):
        self.assertTrue(has_added_doi([
            record('success', 'Successfully updated'),
            record('success', 'Successfully added')]))
        self.assertFalse(has_added_doi(
            [record('success', 'Successfully updated')]))


if __name__ == '__main__':
    unittest.main()
