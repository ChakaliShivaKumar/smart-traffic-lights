import torch
import copy

def federated_avg(models):
    avg_model = copy.deepcopy(models[0])
    for key in avg_model.state_dict().keys():
        for i in range(1, len(models)):
            avg_model.state_dict()[key] += models[i].state_dict()[key]
        avg_model.state_dict()[key] = torch.div(avg_model.state_dict()[key], len(models))
    return avg_model
