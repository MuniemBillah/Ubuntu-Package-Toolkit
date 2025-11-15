# Quick Start Guide

Get started with Ubuntu Package Toolkit in 5 minutes!

## 1. Install

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y dpkg-dev debhelper lintian build-essential

# Install the toolkit
cd ubuntu-pkg-toolkit
pip install -e .
```

## 2. Build Your First Package

```bash
# Build the example package
ubupkg build binary examples/simple-package

# Check the output
ls build/
```

You should see: `hello-world_1.0.0-1_all.deb`

## 3. Test the Package

```bash
# Check quality
ubupkg check lintian build/hello-world_1.0.0-1_all.deb

# Install it
sudo dpkg -i build/hello-world_1.0.0-1_all.deb

# Run it
hello-world

# Remove it
sudo apt-get remove hello-world
```

## 4. Create a Repository

```bash
# Initialize repository
ubupkg repo init ./my-repo

# Add your package
ubupkg repo add ./my-repo build/hello-world_1.0.0-1_all.deb

# Build the repository indexes
ubupkg repo build ./my-repo

# Get the sources.list entry
ubupkg repo sources-entry ./my-repo
```

## 5. Check Dependencies

```bash
# Check package dependencies
ubupkg check depends python3 --tree

# Check reverse dependencies
ubupkg check rdepends libc6
```

## Next Steps

- Read the full [TESTING_GUIDE.md](TESTING_GUIDE.md) for comprehensive testing instructions
- Check out [examples/simple-package](examples/simple-package) for package structure
- Run `ubupkg --help` to see all available commands
- Run `ubupkg <command> --help` for command-specific help

## Common Commands

```bash
# Build commands
ubupkg build binary <source-dir>       # Build .deb package
ubupkg build source <source-dir>       # Build source package
ubupkg build info <source-dir>         # Show package info
ubupkg build clean <source-dir>        # Clean build artifacts

# Repository commands
ubupkg repo init <path>                # Initialize repository
ubupkg repo add <repo> <package>       # Add package
ubupkg repo build <repo>               # Build indexes
ubupkg repo sources-entry <repo>       # Get sources.list

# Check commands
ubupkg check lintian <package>         # Run quality checks
ubupkg check depends <package>         # Check dependencies
ubupkg check rdepends <package>        # Reverse dependencies
```

## Getting Help

- Command help: `ubupkg <command> --help`
- Full documentation: See README.md
- Testing guide: See TESTING_GUIDE.md

Happy packaging! 📦
