from test_support import *
from mission09 import *
def check(c):
    i=c['input'];e=c.get('expected',c.get('expected_error'))
    artifacts=None
    if c['id']=='AC-RES-007':
        ref=i['source_code_revisions'][0];key=(ref['repository'],ref['revision'],ref['path'])
        raw=(Path(os.environ['AZWORX_ANCHORS'])/ref['repository']/ref['path']).read_bytes()
        assert digest(raw)==c['expected_verified_sha256']
        artifacts={key:digest(raw)}
    actual=validate(i,verified_artifacts=artifacts,spec_parameters=c.get('referenced_spec_parameters'))
    assert (not actual)==e['valid'],actual
    assert set(e.get('error_codes',[]))<=set(actual),actual
class Acceptance(unittest.TestCase):pass
install(Acceptance,check)
