"""Evidence lifecycle checks; no execution or review certification."""
from support import *

def validate(record,*,verified_artifacts=None,spec_parameters=None):
    codes=[]
    def flag(c):
        if c not in codes:codes.append(c)
    try:finite(record)
    except ContractError: return ['ERR_NONFINITE']
    if record.get('contract_id')=='research.experiment-spec.v0.1':
        if record.get('experiment_category')=='confirmatory' and not record.get('hypothesis'):flag('ERR_MISSING_HYPOTHESIS_FOR_CONFIRMATORY')
        if not record.get('methodology',{}).get('protocol_steps') or not record.get('methodology',{}).get('design_summary'):flag('ERR_MISSING_METHODOLOGY')
        if not record.get('model_references'):flag('ERR_MISSING_MODEL_PROVENANCE')
        if record.get('uses_dataset') and not record.get('dataset_references'):flag('ERR_MISSING_DATASET_REFERENCES')
    elif record.get('contract_id')=='research.experiment-record.v0.1':
        status=record.get('execution_status')
        if status=='NOT_RUN' and record.get('observed_results') is not None:
            flag('ERR_NOT_RUN_CONTAINS_OBSERVED_RESULTS')
            if record.get('expected_results')==record.get('observed_results'):flag('ERR_EXPECTED_OBSERVED_CONFLATION')
        if status in ('COMPLETED','FAILED','INCONCLUSIVE') and not all(record.get(k) for k in ('execution_id','execution_timestamp_utc','execution_environment')):
            flag('ERR_COMPLETED_MISSING_EXECUTION_EVIDENCE')
        if spec_parameters is not None:
            actual=record.get('actual_parameters',{})
            changes={k for k in set(actual)|set(spec_parameters) if actual.get(k)!=spec_parameters.get(k)}
            documented={x.get('parameter_name',x.get('parameter')) for x in record.get('deviations_from_spec',[])}
            if changes-documented:flag('ERR_UNDOCUMENTED_PARAMETER_DEVIATION')
        if record.get('evidence_level') in ('L3','L4'):
            flag('ERR_UNSUPPORTED_EVIDENCE_LEVEL_PROMOTION')
            if record.get('evidence_level')=='L3' and not any(x.get('independent_from_original_team') and x.get('executor_type')!='automated_ci' for x in record.get('reproduction_records',[])):flag('ERR_INVALID_REPRODUCTION_RECORD')
        rights=record.get('rights',{})
        if rights and rights.get('license')!='NOASSERTION':flag('ERR_SAFETY_OR_RIGHTS_VIOLATION')
    for ref in record.get('model_references',[])+record.get('source_code_revisions',[]):
        if not issha(ref.get('revision'),40):flag('ERR_INVALID_GIT_REVISION_PIN')
        if ref.get('sha256') is not None:
            key=(ref.get('repository'),ref.get('revision'),ref.get('path'))
            if not issha(ref['sha256']) or (verified_artifacts is not None and verified_artifacts.get(key)!=ref['sha256']):flag('ERR_SHA256_FORMAT_OR_MISMATCH')
    try:schema_validate(record)
    except ContractError:flag('ERR_MISSING_REQUIRED_FIELD')
    return codes
