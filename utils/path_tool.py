import os


def get_project_root():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    return os.path.dirname(current_dir)


def get_absolute_path(relative_path):
    project_root = get_project_root()
    return os.path.abspath(os.path.join(project_root, relative_path))