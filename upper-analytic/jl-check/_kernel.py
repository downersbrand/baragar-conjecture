"""Load the stored interval kernel (E3' exponents) from ../outputs without changing it."""
import importlib.util
from pathlib import Path

WRAPPER = (Path(__file__).resolve().parent.parent
           / "outputs/baragar_e3prime_review_20261001/verify_e3prime_interval.py")


def load():
    spec = importlib.util.spec_from_file_location("e3prime_wrapper", WRAPPER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.kernel()
