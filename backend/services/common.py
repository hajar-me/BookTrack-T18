import repository as repo
from utils.responses import ApiError


def fields(row, names):
    return {name: getattr(row, name) for name in names.split()}


def required(model, key, lock=False):
    row = repo.get(model, key, lock)
    if row is None:
        raise ApiError(f"{model.__name__} not found.", 404)
    return row
