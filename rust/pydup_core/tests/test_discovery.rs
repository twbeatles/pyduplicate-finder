#[cfg(not(windows))]
use pydup_core::discovery::{DiscoveryConfig, run_discovery};
#[cfg(not(windows))]
use std::collections::HashSet;

// Mirrors the Python fallback: on non-Windows, include/exclude patterns and
// system-file names match case-sensitively.
#[cfg(not(windows))]
#[test]
fn test_posix_case_sensitive_matching() {
    let dir = tempfile::tempdir().unwrap();
    std::fs::write(dir.path().join("UPPER.TXT"), b"upper").unwrap();
    std::fs::write(dir.path().join("lower.txt"), b"lower").unwrap();
    std::fs::write(dir.path().join("THUMBS.DB"), b"sys").unwrap();

    let patterns = vec!["*.TXT".to_string()];
    let empty: Vec<String> = vec![];
    let config = DiscoveryConfig {
        extensions: None,
        min_size: 0,
        skip_hidden: true,
        follow_symlinks: false,
        protect_system: false,
        protected_paths: &empty,
        include_patterns: &empty,
        exclude_patterns: &patterns,
    };
    let res = run_discovery(&[dir.path().to_string_lossy().to_string()], &config, None);
    let names: HashSet<String> = res
        .files
        .iter()
        .map(|f| {
            std::path::Path::new(&f.path)
                .file_name()
                .unwrap()
                .to_string_lossy()
                .to_string()
        })
        .collect();
    assert!(names.contains("lower.txt"));
    assert!(names.contains("THUMBS.DB"));
    assert!(!names.contains("UPPER.TXT"));
    assert!(res.errors.is_empty());
}
