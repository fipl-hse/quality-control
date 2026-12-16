
"""
Check execution of Python files in seminars.
"""

from pathlib import Path

from logging518.config import fileConfig

from quality_control.cli_unifier import (
    _run_console_tool,
    choose_python_exe,
)
from quality_control.console_logging import get_child_logger
from quality_control.static_checks.check_black import QualityControlArgumentsParser

logger = get_child_logger(__file__)


def check_execution_on_paths(
    paths: list[Path], root_dir: Path
) -> list[Path]:
    """
    Check execution of Python files.

    Args:
        paths (list[Path]): List of Python files.
        root_dir (Path): Root directory of the project.

    Returns:
        list[Path]: List of files that failed to execute.
    """
    failed_files = []

    for path in paths:
        logger.info(f"Checking execution of {path}")

        try:
            stdout, stderr, return_code = _run_console_tool(
                str(choose_python_exe(lab_path=root_dir)),
                [str(path)],
                debug=True,
                cwd=root_dir,
                stdin=-3,
                timeout=30,
                check=False,
            )

            if return_code != 0:
                logger.error(f"Execution failed: {path}")
                if stderr:
                    logger.error(stderr)
                failed_files.append(path)
            else:
                logger.info(f"Successfully executed: {path}")

        except Exception as error:
            logger.error(f"Error while executing {path}: {error}")
            failed_files.append(path)

    return failed_files


def main() -> None:
    """
    Entrypoint for the module.
    """
    args = QualityControlArgumentsParser(underscores_to_dashes=True).parse_args()

    root_dir = args.root_dir.resolve()
    toml_config = (
        args.toml_config_path or (root_dir / "pyproject.toml")
    ).resolve()

    fileConfig(toml_config)

    seminars_dir = root_dir / "seminars"
    python_files = sorted(seminars_dir.rglob("*.py"))

    if not python_files:
        logger.error("No Python files found in seminars.")
        raise SystemExit(1)

    failed_files = check_execution_on_paths(
        paths=python_files,
        root_dir=root_dir,
    )

    if failed_files:
        logger.error("The following files failed to execute:")
        for path in failed_files:
            logger.error(str(path))
        raise SystemExit(1)

    logger.info("All Python files executed successfully.")


if __name__ == "__main__":
    main()
