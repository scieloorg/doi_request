import requests

from crossref.diagnostic import parse_diagnostic
from tasks.exceptions import ComunicationError, RequestError
from tasks.settings import crossref_client


def fetch_diagnostic(deposit):
    """Consulta o Crossref e devolve o diagnóstico do último envio.

    A mensagem original da falha de rede contém a URL com usuário e senha.
    Só o tipo do erro segue adiante, e ``from None`` a tira do traceback.
    """
    try:
        result = crossref_client.request_doi_status(deposit.doi_batch_id)
    except requests.RequestException as exc:
        raise ComunicationError(type(exc).__name__) from None

    if result.status_code != 200:
        raise RequestError('HTTP status code %d' % result.status_code)

    return parse_diagnostic(result.content)


def pagination_ruler(limit, total, offset):
    """
    This function returns a list of pagination links according to the given
    definitions.
    """

    ruler = []

    current_index = 0
    for ndx, item in enumerate(range(0, total+limit, limit)):
        page = int((item/limit)) + 1
        if page < 1:
            continue
        current = True if int((offset/limit))+1 == page else False
        if current is True:
            current_index = ndx
        page_offset = item
        start_range = page_offset + 1
        end_range = page_offset + limit
        if end_range < total:
            ruler.append((page, current, page_offset, start_range, end_range))
        else:
            ruler.append((page, current, page_offset, start_range, total))
            break

    if current_index == 1:
        return ruler[current_index-1:current_index+4]

    if current_index == 0:
        return ruler[current_index:current_index+5]

    if current_index+2 == len(ruler):
        return ruler[current_index-3:]

    if current_index+1 == len(ruler):
        return ruler[current_index-4:]

    return ruler[current_index-2:current_index+3]
