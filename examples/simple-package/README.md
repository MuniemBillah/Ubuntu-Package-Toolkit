# Simple Package Example

This is a minimal working example of a Debian package.

## Structure

```
simple-package/
├── debian/
│   ├── control      # Package metadata
│   ├── changelog    # Version history
│   ├── rules        # Build rules
│   └── copyright    # License information
└── src/
    └── hello-world  # Simple bash script
```

## Building

From the project root:

```bash
# Build binary package
ubupkg build binary examples/simple-package

# Build source package
ubupkg build source examples/simple-package

# View package info
ubupkg build info examples/simple-package
```

## What Gets Built

- `hello-world_1.0.0-1_all.deb` - The installable package
- Package contains `/usr/bin/hello-world` script

## Testing the Package

```bash
# Install the built package
sudo dpkg -i build/hello-world_1.0.0-1_all.deb

# Run the installed script
hello-world

# Remove the package
sudo apt-get remove hello-world
```

## Quality Checks

```bash
# Run lintian checks
ubupkg check lintian build/hello-world_1.0.0-1_all.deb

# Check dependencies
ubupkg check depends hello-world
```
