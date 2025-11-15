# Ubuntu Package Toolkit - Testing Guide

This guide provides comprehensive instructions for testing all features of the Ubuntu Package Toolkit.

## Prerequisites

### System Requirements

- Ubuntu 20.04+ or Debian 11+
- Python 3.9 or higher
- Minimum 1GB free disk space

### Install System Dependencies

```bash
sudo apt-get update
sudo apt-get install -y \
    dpkg-dev \
    debhelper \
    lintian \
    build-essential \
    python3-pip \
    python3-venv
```

## Installation

### 1. Clone or Extract the Project

```bash
cd ubuntu-pkg-toolkit
```

### 2. Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# OR
venv\Scripts\activate  # On Windows
```

### 3. Install the Package

```bash
# Install in development mode
pip install -e .

# Install with development dependencies
pip install -e ".[dev]"
```

### 4. Verify Installation

```bash
ubupkg --version
ubupkg info
```

Expected output:
```
Ubuntu Package Toolkit v1.0.0
```

## Test Suite Execution

### Run All Tests

```bash
# Basic test run
pytest

# With verbose output
pytest -v

# With coverage report
pytest --cov=ubuntupkg --cov-report=html

# Run specific test file
pytest tests/test_builder.py
```

### Expected Results

All tests should pass. You should see output similar to:

```
================== test session starts ===================
collected 25 items

tests/test_builder.py ........          [ 32%]
tests/test_dependencies.py .......      [ 60%]
tests/test_repository.py ..........     [100%]

================== 25 passed in 2.50s ===================
```

## Feature Testing

### 1. Package Building Tests

#### Test 1.1: Build Example Package

```bash
cd examples/simple-package
ubupkg build binary .
```

**Expected Result:**
- Build completes successfully
- Creates `build/hello-world_1.0.0-1_all.deb`
- No errors in output

**Verification:**
```bash
ls -lh build/
```

#### Test 1.2: View Package Information

```bash
ubupkg build info examples/simple-package
```

**Expected Result:**
- Displays package metadata table
- Shows: Package, Version, Maintainer, Architecture, Description

#### Test 1.3: Build Source Package

```bash
ubupkg build source examples/simple-package --output ./source-build
```

**Expected Result:**
- Creates `.dsc`, `.tar.gz`, and `.debian.tar.xz` files
- All files appear in `source-build/` directory

**Verification:**
```bash
ls -lh source-build/
```

#### Test 1.4: Clean Build Artifacts

```bash
ubupkg build clean examples/simple-package
```

**Expected Result:**
- Removes build artifacts
- debian/files and debian/.debhelper/ cleaned
- No error messages

### 2. Repository Management Tests

#### Test 2.1: Initialize Repository

```bash
ubupkg repo init ./test-repo --name myrepo
```

**Expected Result:**
- Creates repository structure
- `test-repo/pool/` and `test-repo/dists/` directories created

**Verification:**
```bash
tree test-repo/
```

#### Test 2.2: Add Package to Repository

```bash
ubupkg repo add ./test-repo build/hello-world_1.0.0-1_all.deb
```

**Expected Result:**
- Package copied to pool directory
- Success message displayed
- Package appears in `test-repo/pool/myrepo/main/h/hello-world/`

**Verification:**
```bash
find test-repo/pool -name "*.deb"
```

#### Test 2.3: Build Repository Indexes

```bash
ubupkg repo build ./test-repo \
    --distribution focal \
    --architecture amd64 \
    --component main
```

**Expected Result:**
- Creates `Packages` and `Packages.gz` files
- Creates `Release` file
- Success message displayed

**Verification:**
```bash
cat test-repo/dists/focal/Release
cat test-repo/dists/focal/main/binary-amd64/Packages
```

#### Test 2.4: Generate sources.list Entry

```bash
ubupkg repo sources-entry ./test-repo --distribution focal
```

**Expected Result:**
- Outputs a valid APT sources.list line
- Format: `deb file:///path/to/test-repo focal main`

### 3. Quality Check Tests

#### Test 3.1: Lintian Package Check

```bash
ubupkg check lintian build/hello-world_1.0.0-1_all.deb
```

**Expected Result:**
- Runs lintian checks
- Displays results table with counts
- Shows any errors, warnings, or info messages

**Note:** Some warnings are expected for example packages.

#### Test 3.2: Pedantic Lintian Check

```bash
ubupkg check lintian build/hello-world_1.0.0-1_all.deb --pedantic
```

**Expected Result:**
- More comprehensive checks
- May show additional pedantic-level issues
- All issues clearly categorized

#### Test 3.3: Source Directory Check

```bash
ubupkg check lintian examples/simple-package
```

**Expected Result:**
- Validates debian/ directory structure
- Checks for required files
- Reports any structural issues

#### Test 3.4: Dependency Checking

```bash
ubupkg check depends bash
```

**Expected Result:**
- Lists dependencies for bash
- Shows available/unavailable status
- Displays count of resolved packages

**Verification:**
```bash
# With dependency tree
ubupkg check depends bash --tree

# With recommended packages
ubupkg check depends python3 --recommends
```

#### Test 3.5: Reverse Dependency Check

```bash
ubupkg check rdepends libc6
```

**Expected Result:**
- Lists packages that depend on libc6
- Shows count of reverse dependencies
- May show many packages (libc6 is widely used)

### 4. Advanced Feature Tests

#### Test 4.1: Multi-Architecture Build

```bash
# Note: This requires cross-compilation tools
# sudo apt-get install crossbuild-essential-arm64

ubupkg build binary examples/simple-package --arch arm64
```

**Expected Result:**
- Builds package for arm64 architecture
- Creates `hello-world_1.0.0-1_arm64.deb` (if cross-tools available)

#### Test 4.2: Multiple Components Repository

```bash
ubupkg repo build ./test-repo \
    --distribution focal \
    --architecture amd64 \
    --component main \
    --component contrib
```

**Expected Result:**
- Builds indexes for both components
- Creates separate Packages files for each component

#### Test 4.3: Verbose Mode

```bash
ubupkg -v build binary examples/simple-package
```

**Expected Result:**
- Displays detailed debug information
- Shows all subprocess commands
- More verbose logging output

## Integration Testing

### Test INT-1: Complete Workflow

Test the complete workflow from build to repository:

```bash
# 1. Build package
ubupkg build binary examples/simple-package

# 2. Check quality
ubupkg check lintian build/hello-world_1.0.0-1_all.deb

# 3. Initialize repository
ubupkg repo init ./my-repo

# 4. Add package
ubupkg repo add ./my-repo build/hello-world_1.0.0-1_all.deb

# 5. Build repository
ubupkg repo build ./my-repo

# 6. Get sources.list entry
ubupkg repo sources-entry ./my-repo
```

**Expected Result:**
- All steps complete successfully
- No errors at any stage
- Final repository is usable

### Test INT-2: Install and Test Package

```bash
# Build the package
cd examples/simple-package
ubupkg build binary .

# Install
sudo dpkg -i build/hello-world_1.0.0-1_all.deb

# Test
hello-world

# Verify installation
dpkg -l | grep hello-world
dpkg -L hello-world

# Remove
sudo apt-get remove hello-world
```

**Expected Result:**
- Package installs without errors
- `hello-world` command works
- Package information shows correct version
- Files listed correctly
- Clean removal

## Troubleshooting

### Issue: "Command not found: ubupkg"

**Solution:**
```bash
# Ensure package is installed
pip install -e .

# Or add to PATH
export PATH=$PATH:~/.local/bin
```

### Issue: "debian/rules: Permission denied"

**Solution:**
```bash
chmod +x examples/simple-package/debian/rules
```

### Issue: "dpkg-buildpackage: command not found"

**Solution:**
```bash
sudo apt-get install dpkg-dev
```

### Issue: "lintian: command not found"

**Solution:**
```bash
sudo apt-get install lintian
```

### Issue: Tests failing with import errors

**Solution:**
```bash
# Install in editable mode
pip install -e .

# Or run pytest with PYTHONPATH
PYTHONPATH=src pytest
```

## Performance Testing

### Build Performance Test

```bash
time ubupkg build binary examples/simple-package
```

**Expected:**
- Completes in < 10 seconds for simple package

### Repository Build Performance

```bash
# Add multiple packages first
for i in {1..10}; do
    cp build/hello-world_1.0.0-1_all.deb ./test-repo/pool/myrepo/main/h/hello-world/hello-world-$i.deb
done

time ubupkg repo build ./test-repo
```

**Expected:**
- Scales linearly with package count
- Should handle 10 packages in < 5 seconds

## Coverage Testing

Generate coverage report:

```bash
pytest --cov=ubuntupkg --cov-report=html --cov-report=term

# View HTML report
xdg-open htmlcov/index.html  # Linux
open htmlcov/index.html      # Mac
```

**Expected Coverage:**
- Overall: > 80%
- Core modules (builder, dependencies, repository): > 85%
- CLI commands: > 70%

## Test Checklist

Use this checklist to verify all features:

- [ ] Installation completes successfully
- [ ] `ubupkg --version` works
- [ ] Unit tests pass (pytest)
- [ ] Build binary package works
- [ ] Build source package works
- [ ] Package information display works
- [ ] Repository initialization works
- [ ] Adding packages to repository works
- [ ] Repository index building works
- [ ] Lintian checks work
- [ ] Dependency resolution works
- [ ] Reverse dependency checks work
- [ ] Example package builds successfully
- [ ] Example package can be installed
- [ ] Verbose mode provides debug info
- [ ] All commands have `--help`
- [ ] Error messages are clear

## Reporting Issues

If you find bugs or issues:

1. **Collect Information:**
   ```bash
   ubupkg --version
   python3 --version
   lsb_release -a
   ```

2. **Run with Verbose Mode:**
   ```bash
   ubupkg -v <failing-command>
   ```

3. **Include:**
   - Command that failed
   - Full error message
   - System information
   - Python version
   - Any relevant logs

## Success Criteria

The toolkit is working correctly if:

✅ All unit tests pass
✅ Example package builds successfully  
✅ Built package can be installed with dpkg
✅ Repository can be created and indexed
✅ Lintian checks run without crashes
✅ Dependency resolution works for common packages
✅ All CLI commands respond to --help
✅ Error messages are informative

## Additional Resources

- Debian Policy Manual: https://www.debian.org/doc/debian-policy/
- Ubuntu Packaging Guide: https://packaging.ubuntu.com/html/
- Lintian Tags: https://lintian.debian.org/tags.html

---

**Happy Testing!** 🚀

For questions or issues, please check the main README or open an issue on GitHub.
