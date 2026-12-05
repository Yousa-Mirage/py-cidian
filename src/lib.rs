use cidian_core::Format;
use pyo3::create_exception;
use pyo3::exceptions::{PyException, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList, PyModule, PyTuple};

create_exception!(_core, CidianError, PyException);

/// Parse a supported dictionary file and return a Python-friendly data model.
#[pyfunction]
fn parse_file(py: Python<'_>, path: &str, format: &str) -> PyResult<Py<PyDict>> {
    let format = format
        .parse::<Format>()
        .map_err(|error| PyValueError::new_err(error.to_string()))?;
    let dictionary = cidian_core::parse_file(path, format)
        .map_err(|error| CidianError::new_err(error.to_string()))?;
    dictionary_to_dict(py, dictionary, format)
}

/// Parse supported dictionary data and return a Python-friendly data model.
#[pyfunction]
fn parse_bytes(py: Python<'_>, data: &[u8], format: &str) -> PyResult<Py<PyDict>> {
    let format = format
        .parse::<Format>()
        .map_err(|error| PyValueError::new_err(error.to_string()))?;
    let dictionary = cidian_core::parse(data, format)
        .map_err(|error| CidianError::new_err(error.to_string()))?;
    dictionary_to_dict(py, dictionary, format)
}

fn dictionary_to_dict(
    py: Python<'_>,
    dictionary: cidian_core::Dictionary,
    format: Format,
) -> PyResult<Py<PyDict>> {
    let metadata = PyDict::new(py);
    metadata.set_item("name", dictionary.metadata.name)?;
    metadata.set_item("category", dictionary.metadata.category)?;
    metadata.set_item("description", dictionary.metadata.description)?;
    metadata.set_item("extra", dictionary.metadata.extra)?;

    let entries = PyList::empty(py);
    for entry in dictionary.entries {
        entries.append((entry.word, entry.code, entry.weight))?;
    }

    let result = PyDict::new(py);
    result.set_item("metadata", metadata)?;
    result.set_item("entries", entries)?;
    result.set_item("format", format.as_str())?;
    Ok(result.unbind())
}

/// Native parsing primitives for the `cidian` Python package.
#[pymodule]
fn _core(module: &Bound<'_, PyModule>) -> PyResult<()> {
    let formats = PyTuple::new(module.py(), Format::ALL.map(Format::as_str))?;
    module.add("SUPPORTED_FORMATS", formats)?;
    module.add("CidianError", module.py().get_type::<CidianError>())?;
    module.add_function(wrap_pyfunction!(parse_bytes, module)?)?;
    module.add_function(wrap_pyfunction!(parse_file, module)?)?;
    Ok(())
}
