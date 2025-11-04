# Changelog

All notable changes to the My Smart Plants project are documented in this file.

## [Unreleased] - Code Quality Improvements

### Added
- **Type hints** throughout the entire codebase for better type safety and IDE support
- **Comprehensive docstrings** for all modules, classes, and functions following Google style
- **Custom exception classes** (`SerialPortNotFoundError`, `SensorDataError`) for better error handling
- **Logging system** replacing all `print()` statements with proper logging
- **Configuration validation** to ensure all required config values are present and valid
- **Unit tests** with pytest covering core functionality in `utils.py`, `sensors.py`, and `constants.py`
- **Development tools**:
  - `requirements-dev.txt` with pytest, pylint, black, mypy, and flake8
  - `pytest.ini` for test configuration
  - `.pylintrc` for code quality settings
  - `Makefile` with common development commands
- **Constants** for magic numbers:
  - `SERIAL_BAUDRATE`, `SERIAL_TIMEOUT`, `MAX_SENSOR_READ_ATTEMPTS`
  - `DATE_FORMAT_REPORT`, `DATE_FORMAT_EMAIL`
  - `MOISTURE_LEVELS`, `PLANT_LINE_NUMBER`, `DATE_LINE_NUMBER`

### Changed
- **Improved error handling** with proper exception types and try-except blocks
- **Path handling** using `pathlib.Path` instead of string concatenation
- **Resource management** with proper cleanup in `finally` blocks
- **Code structure**:
  - Added `main()` functions to `app.py` and `reporter.py`
  - Better separation of concerns
  - More descriptive variable names (e.g., `plants_csv` → `PLANTS_CSV`)
- **Requirements.txt** now includes version constraints for reproducibility
- **Better .gitignore** covering more development artifacts

### Fixed
- **Critical bug**: Date format in `reporter.py` was using `%M` (minutes) instead of `%m` (month)
- **Exception raising**: Changed from raising strings to proper exception classes in `sensors.py`
- **Serial port management**: Now properly closes serial connections in all cases
- **File handling**: Removed redundant `file.close()` calls (context managers handle this)
- **Error messages**: More descriptive and consistent across the application

### Improved
- **Logging**: Structured logging with appropriate levels (INFO, WARNING, ERROR)
- **Error messages**: More informative error messages with context
- **Code readability**: Better formatting, comments, and organization
- **Type safety**: Complete type hints enable static type checking with mypy
- **Testability**: Modular design makes unit testing easier
- **Documentation**: Every function now has clear documentation of parameters, returns, and exceptions

### Technical Debt Addressed
- ✅ No logging system → Comprehensive logging with Python's logging module
- ✅ No type hints → Full type hints across all modules
- ✅ No docstrings → Complete docstrings for all public APIs
- ✅ Print statements everywhere → Replaced with proper logging
- ✅ Magic numbers → Extracted to named constants
- ✅ Poor error handling → Custom exceptions and proper error propagation
- ✅ No tests → Unit tests with good coverage
- ✅ Hard-coded paths → Using pathlib for cross-platform compatibility
- ✅ No input validation → Configuration validation on startup
- ✅ Date format bug → Fixed and documented

### Development Experience Improvements
- Added `make test` for running tests
- Added `make lint` for code quality checks
- Added `make format` for automatic code formatting
- Added `make install-dev` for setting up development environment
- Test coverage reporting with pytest-cov
- Static type checking with mypy

---

## [0.1.0.0] - Initial Release

Initial version with basic plant monitoring functionality.
