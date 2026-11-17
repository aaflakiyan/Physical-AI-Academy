import pytest
import numpy as np
from physical_ai_lab.embodiment import (EmbodimentError, validate_joint_action,
                                        make_joint_action, reference_controller, SCHEMA, FRAME)
from physical_ai_lab.smolvla_contract import (CheckpointMismatch,
                                              describe_checkpoint_features, validate_checkpoint_mapping)


def obs():
    return {'q_rad':[-0.65,1.35], 'target_xy_m':[0.45,0.35],
            'time_s':1.25, 'control_period_s':0.05}


def test_reference_action_bounded():
    o=obs()
    a=reference_controller(o)
    assert np.all(np.abs(np.asarray(a['positions'])-o['q_rad']) <= 0.075)
    assert len(validate_joint_action(a,o)) == 2


@pytest.mark.parametrize('field,value', [('unit','degrees'), ('frame','world'),
                                       ('robot','unknown'), ('kind','torque'),
                                       ('schema','invalid')])
def test_wrong_metadata_rejected(field,value):
    o=obs(); a=reference_controller(o); a[field]=value
    with pytest.raises(EmbodimentError): validate_joint_action(a,o)


def test_wrong_shape_and_bounds():
    o=obs(); a=reference_controller(o)
    for values in ([0], [0,0,0], [float('nan'),0], [-0.65+0.9,1.35], [4.0,0]):
        a['positions']=values
        with pytest.raises(EmbodimentError): validate_joint_action(a,o)


def test_stale_prediction_and_extra_fields():
    o=obs(); a=reference_controller(o);a['based_on_time_s']=0.0
    with pytest.raises(EmbodimentError):validate_joint_action(a,o)
    a=reference_controller(o); a['confidence']=1
    with pytest.raises(EmbodimentError):validate_joint_action(a,o)


def test_feature_contract_inspection():
    summary=describe_checkpoint_features({
        'observation.state':{'shape':[2], 'type':'STATE'},
        'action':{'shape':[25,2], 'type':'ACTION'},
        'observation.images.top':{'shape':[3,256,256], 'type':'VISUAL'}})
    r=validate_checkpoint_mapping(summary,state_key='observation.state',
                                  action_key='action',image_key='observation.images.top')
    assert r['shape_compatible'] and not r['executable']


def test_mismatched_checkpoint_rejected():
    features={'s':{'shape':[6]}, 'a':{'shape':[7]}, 'i':{'shape':[3,256,256]}}
    with pytest.raises(CheckpointMismatch):
        validate_checkpoint_mapping(features,state_key='s',action_key='a',image_key='i')


def test_no_implicit_lerobot_install():
    from physical_ai_lab.smolvla_contract import load_policy
    with pytest.raises(ValueError):load_policy('')
