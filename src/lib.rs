use std::collections::BTreeMap;

use pyo3::create_exception;
use pyo3::exceptions::{PyException, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList, PyModule};

create_exception!(_core, CidianError, PyException);

/// Parse a supported dictionary file and return a Python-friendly data model.
#[pyfunction]
fn parse_file(py: Python<'_>, path: &str, format: &str) -> PyResult<Py<PyDict>> {
    let dictionary = match format {
        "scel" => cidian_core::scel::parse_file(path),
        "qcel" => cidian_core::qcel::parse_file(path),
        "qpyd" => cidian_core::qpyd::parse_file(path),
        "bdict" => cidian_core::bdict::parse_file(path),
        "bcd" => cidian_core::bcd::parse_file(path),
        _ => {
            return Err(PyValueError::new_err(format!(
                "unsupported dictionary format {format:?}"
            )));
        }
    }
    .map_err(|error| CidianError::new_err(error.to_string()))?;

    let metadata = PyDict::new(py);
    metadata.set_item("name", dictionary.metadata.name)?;
    metadata.set_item("category", dictionary.metadata.category)?;
    metadata.set_item("description", dictionary.metadata.description)?;
    metadata.set_item("extra", extra_to_dict(py, dictionary.metadata.extra)?)?;

    let entries = PyList::empty(py);
    for entry in dictionary.entries {
        entries.append((entry.word, entry.code, entry.weight))?;
    }

    let result = PyDict::new(py);
    result.set_item("metadata", metadata)?;
    result.set_item("entries", entries)?;
    result.set_item("format", format)?;
    Ok(result.unbind())
}

fn extra_to_dict(py: Python<'_>, extra: BTreeMap<String, String>) -> PyResult<Py<PyDict>> {
    let result = PyDict::new(py);
    for (key, value) in extra {
        result.set_item(key, value)?;
    }
    Ok(result.unbind())
}

/// Native parsing primitives for the `cidian` Python package.
#[pymodule]
fn _core(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add("CidianError", module.py().get_type::<CidianError>())?;
    module.add_function(wrap_pyfunction!(parse_file, module)?)?;
    Ok(())
}
