import sys
import warnings
from getpass import GetPassWarning, getpass

from sqlalchemy.exc import SQLAlchemyError

from database import SessionLocal
from services.usuario import ErrorCreacionAdministrador, crear_administrador


def main() -> int:
    try:
        email = input("Email del administrador: ")
        with warnings.catch_warnings():
            warnings.simplefilter("error", GetPassWarning)
            password = getpass("Contraseña: ")
            confirmacion = getpass("Confirmá la contraseña: ")

        if password != confirmacion:
            print("Las contraseñas no coinciden.", file=sys.stderr)
            return 1

        with SessionLocal() as db:
            crear_administrador(db, email, password)
    except (EOFError, KeyboardInterrupt):
        print("\nOperación cancelada.", file=sys.stderr)
        return 1
    except GetPassWarning:
        print("Usá una terminal interactiva que pueda ocultar la contraseña.", file=sys.stderr)
        return 1
    except ErrorCreacionAdministrador as error:
        print(error, file=sys.stderr)
        return 1
    except SQLAlchemyError:
        print("No se pudo guardar el administrador. Revisá la conexión y las migraciones.", file=sys.stderr)
        return 1

    print("Administrador activo creado correctamente.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
