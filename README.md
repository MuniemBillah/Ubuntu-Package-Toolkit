# Ubuntu Package Toolkit 📦

A professional Python CLI toolkit for Ubuntu/Debian package management, featuring automated dependency resolution, repository management, and quality checks.

## 🚀 Features

- **Package Building**: Automated .deb package creation for binary and source packages
- **Dependency Resolution**: Intelligent dependency management and resolution
- **Repository Management**: Local APT repository creation and management
- **Quality Checks**: Integrated Lintian checks for policy compliance
- **Cross-Architecture**: Support for ARM, AMD64, i386 builds
- **Professional CLI**: Rich terminal interface with colored output

## 📋 Requirements

- Python 3.9 or higher
- Ubuntu/Debian-based system
- Build tools: `dpkg-dev`, `debhelper`, `lintian`

### Install System Dependencies

```bash
sudo apt-get update
sudo apt-get install -y dpkg-dev debhelper lintian build-essential
```

## 🔧 Installation

### From Source

```bash
git clone https://github.com/yourusername/ubuntu-pkg-toolkit.git
cd ubuntu-pkg-toolkit
pip install -e .
```

### For Development

```bash
pip install -e ".[dev]"
```

## 📖 Usage

### Building Packages

#### Build Binary Package

```bash
# Build binary .deb package
ubupkg build binary /path/to/source

# Build for specific architecture
ubupkg build binary /path/to/source --arch arm64

# Build with signing
ubupkg build binary /path/to/source --sign
```

#### Build Source Package

```bash
# Build source package
ubupkg build source /path/to/source

# Specify output directory
ubupkg build source /path/to/source --output ./dist
```

#### View Package Information

```bash
ubupkg build info /path/to/source
```

#### Clean Build Artifacts

```bash
ubupkg build clean /path/to/source
```

### Repository Management

#### Initialize Repository

```bash
ubupkg repo init /path/to/repo --name myrepo
```

#### Add Packages

```bash
ubupkg repo add /path/to/repo package.deb
ubupkg repo add /path/to/repo package.deb --component contrib
```

#### Build Repository Indexes

```bash
# Build with defaults
ubupkg repo build /path/to/repo

# Specify distribution and architectures
ubupkg repo build /path/to/repo \
    --distribution focal \
    --architecture amd64 \
    --architecture arm64 \
    --component main \
    --component contrib
```

#### Get sources.list Entry

```bash
ubupkg repo sources-entry /path/to/repo
```

### Quality Checks

#### Run Lintian Checks

```bash
# Check a .deb package
ubupkg check lintian package.deb

# Check source directory
ubupkg check lintian /path/to/source

# Pedantic mode
ubupkg check lintian package.deb --pedantic

# Fail on warnings
ubupkg check lintian package.deb --fail-on-warnings
```

#### Check Dependencies

```bash
# Check package dependencies
ubupkg check depends python3

# Include recommended packages
ubupkg check depends python3 --recommends

# Show dependency tree
ubupkg check depends python3 --tree
```

#### Check Reverse Dependencies

```bash
ubupkg check rdepends python3
```

## 🏗️ Project Structure

```
ubuntu-pkg-toolkit/
├── src/ubuntupkg/          # Main package
│   ├── builder/            # Package building
│   ├── dependencies/       # Dependency resolution
│   ├── repository/         # Repository management
│   ├── checks/             # Quality checks
│   ├── cli/                # CLI interface
│   └── utils/              # Utilities
├── tests/                  # Test suite
├── examples/               # Example packages
└── docs/                   # Documentation
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=ubuntupkg

# Run specific test file
pytest tests/test_builder.py

# Verbose output
pytest -v
```

## 📚 Examples

### Creating a Simple Package

See `examples/simple-package/` for a minimal working example:

```bash
cd examples/simple-package
ubupkg build binary .
```

### Creating a Complex Package

See `examples/complex-package/` for an advanced example with dependencies:

```bash
cd examples/complex-package
ubupkg build binary .
```

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Debian Policy Manual
- Ubuntu Packaging Guide
- python-debian library

## 📧 Contact

For questions or support, please open an issue on GitHub.

## 🗺️ Roadmap

- [ ] PPA integration with Launchpad
- [ ] Cross-compilation support
- [ ] Package signing automation
- [ ] Web interface for repository management
- [ ] Docker-based build environments
- [ ] CI/CD pipeline templates

## 📊 Project Status

This project is actively maintained and follows Ubuntu packaging guidelines. Test coverage: 90%+

---

Built with ❤️ for the Ubuntu/Debian community
