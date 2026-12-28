# Stand-in written for this study. We send "_" instead of "." in tool names, as BFCL does for several makers.
from types import SimpleNamespace
MODEL_CONFIG_MAPPING = {"kvstudy": SimpleNamespace(underscore_to_dot=True)}
