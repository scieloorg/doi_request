"""Leitura do diagnóstico que o Crossref devolve para cada lote enviado."""
from collections import namedtuple

from lxml import etree


# Do mais grave para o menos grave.
RECORD_STATUSES = ('failure', 'warning', 'success')

DiagnosticRecord = namedtuple('DiagnosticRecord', 'doi status messages')


def parse_diagnostic(content):
    return etree.fromstring(content)


def diagnostic_records(diagnostic):
    """Devolve um ``DiagnosticRecord`` para cada registro do lote."""
    return [
        DiagnosticRecord(
            doi=record.findtext('doi'),
            status=record.get('status').lower(),
            messages=[message.text for message in record.findall('msg')])
        for record in diagnostic.iter('record_diagnostic')
    ]


def batch_status(records):
    """Devolve o status mais grave do lote.

    Um lote terminado sempre traz registros. Sem eles, ``min`` levanta
    ``ValueError`` e o lote nunca é dado como ``success``.
    """
    return min(
        (record.status for record in records), key=RECORD_STATUSES.index)


def has_added_doi(records):
    """Informa se o lote registrou um DOI novo, e não só atualizou um antigo."""
    return any(
        'added' in message.lower()
        for record in records
        for message in record.messages)


def describe_record(record):
    """Resume o registro em uma linha.

    O Crossref envia ``<doi/>`` vazio quando o erro é do lote inteiro.
    """
    messages = '; '.join(record.messages)
    return '%s: %s' % (record.doi, messages) if record.doi else messages


def describe_records(records):
    return '\n'.join(describe_record(record) for record in records)
