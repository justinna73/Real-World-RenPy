"""Round-trip two dummy keys in an isolated, randomly named Windows entry."""
import importlib.util
from pathlib import Path
import uuid


def main():
    spec = importlib.util.spec_from_file_location(
        "rw_test_vault", Path(__file__).resolve().parents[1] / "game/python-packages/rw_vault.py")
    vault = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vault)
    vault._TARGET = "RealWorldTest/Dummy/" + uuid.uuid4().hex
    if vault.load():
        raise RuntimeError("Test entry already exists")
    try:
        for size in (16,500):
            dummy = "sk-" + "x"*size
            vault.save(dummy)
            if vault.load() != dummy:
                raise AssertionError("Credential round trip failed")
        try:
            vault.save(dummy+"!")
        except OSError as error:
            assert dummy not in str(error)
        else:
            raise AssertionError("Invalid format accepted")
        assert vault.load()==dummy
    finally:
        vault.forget()
    vault.forget()
    assert vault.load()==""
    print("PASS isolated Windows dummy write, read, update, reject, clean up")


if __name__=="__main__":
    main()
