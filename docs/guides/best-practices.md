# Ubuntu/Debian Packaging Best Practices

This guide covers best practices for creating high-quality Debian packages using Ubuntu Package Toolkit.

## Package Structure

### Essential Files

Every Debian package requires these files in the `debian/` directory:

1. **control** - Package metadata
2. **changelog** - Version history
3. **rules** - Build instructions
4. **copyright** - License information

### control File

```
Source: package-name
Section: misc
Priority: optional
Maintainer: Your Name <your.email@example.com>
Build-Depends: debhelper (>= 10)
Standards-Version: 4.5.0
Homepage: https://example.com/package-name

Package: package-name
Architecture: all  # or amd64, any, etc.
Depends: ${shlibs:Depends}, ${misc:Depends}
Description: Short one-line description
 Longer description here.
 Can span multiple lines.
```

**Best Practices:**
- Use descriptive, lowercase package names
- Specify accurate dependencies
- Include a meaningful description
- Set appropriate Architecture (all, any, amd64, etc.)

### changelog File

```
package-name (1.0.0-1) unstable; urgency=medium

  * Initial release
  * Feature one
  * Feature two

 -- Your Name <your.email@example.com>  Mon, 01 Jan 2024 12:00:00 +0000
```

**Best Practices:**
- Follow Debian version format: `upstream-debian`
- Use proper urgency levels (low, medium, high, critical)
- List all significant changes
- Maintain chronological order (newest first)

### rules File

```makefile
#!/usr/bin/make -f

%:
\tdh $@

override_dh_auto_install:
\tdh_auto_install
\t# Custom installation steps
```

**Best Practices:**
- Make executable: `chmod +x debian/rules`
- Use debhelper (dh) for simplicity
- Only override when necessary
- Document custom steps

### copyright File

```
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: package-name
Source: https://example.com/package-name

Files: *
Copyright: 2024 Your Name <your.email@example.com>
License: MIT

License: MIT
 [Full license text here]
```

**Best Practices:**
- Use machine-readable format
- Include all license text
- Credit all contributors
- Match upstream license

## Dependency Management

### Declaring Dependencies

**Runtime Dependencies (Depends):**
```
Depends: python3 (>= 3.8), libc6 (>= 2.28)
```

**Build Dependencies (Build-Depends):**
```
Build-Depends: debhelper (>= 10), python3-dev, gcc
```

**Recommended Packages (Recommends):**
```
Recommends: python3-pip, git
```

**Suggested Packages (Suggests):**
```
Suggests: python3-doc, vim
```

### Best Practices

1. **Minimal Dependencies:** Only depend on what's actually needed
2. **Version Constraints:** Specify minimum versions when features are required
3. **Use ${shlibs:Depends}:** For automatic library dependencies
4. **Use ${misc:Depends}:** For debhelper-generated dependencies

## Architecture Selection

### Common Architectures

- **all** - Architecture-independent (scripts, data, documentation)
- **any** - Can build on any architecture
- **amd64** - 64-bit Intel/AMD
- **arm64** - 64-bit ARM
- **i386** - 32-bit Intel

### Best Practices

- Use `all` for pure Python, Bash scripts, or data
- Use `any` for C/C++ code that compiles everywhere
- Use specific arch only when necessary (hardware-specific code)

## Quality Assurance

### Lintian Checks

Always run lintian before distributing:

```bash
ubupkg check lintian package.deb
ubupkg check lintian package.deb --pedantic
```

### Common Issues to Avoid

1. **Missing copyright file**
2. **Non-executable debian/rules**
3. **Wrong permissions in package files**
4. **Missing dependencies**
5. **Hardcoded paths**
6. **Outdated Standards-Version**

### Policy Compliance

- Follow Debian Policy Manual
- Use standard installation paths:
  - Binaries: `/usr/bin/`
  - Libraries: `/usr/lib/`
  - Documentation: `/usr/share/doc/package-name/`
  - Configuration: `/etc/package-name/`
- Don't modify `/usr/local/` from packages

## Repository Management

### Organizing Packages

```
repository/
├── pool/
│   ├── main/        # Free software
│   ├── contrib/     # Free software with non-free dependencies
│   └── non-free/    # Proprietary software
└── dists/
    └── stable/
        ├── main/
        ├── contrib/
        └── non-free/
```

### Best Practices

1. **Use components appropriately:**
   - main: DFSG-compliant free software
   - contrib: Free software depending on non-free
   - non-free: Proprietary software

2. **Support multiple distributions:**
   - focal (Ubuntu 20.04)
   - jammy (Ubuntu 22.04)
   - bookworm (Debian 12)

3. **Provide multiple architectures:**
   - amd64 (most common)
   - arm64 (ARM servers, Apple Silicon)
   - i386 (legacy 32-bit)

## Version Numbering

### Format

```
[epoch:]upstream-version[-debian-revision]
```

### Examples

- `1.0.0-1` - First Debian packaging of version 1.0.0
- `2.1.5-2` - Second Debian revision of version 2.1.5
- `1:3.0.0-1` - Version 3.0.0 with epoch (for downgrade situations)

### Best Practices

- Increment Debian revision for packaging changes
- Increment upstream version for new upstream releases
- Use epochs only when absolutely necessary
- Follow semantic versioning in upstream version

## Security Considerations

### Package Signing

```bash
# Build with signing
ubupkg build binary package/ --sign

# Sign repository
gpg --armor --detach-sign Release
```

### Best Practices

1. **Sign your packages** for authenticity
2. **Use GPG keys** with proper expiration
3. **Distribute public keys** securely
4. **Verify dependencies** are from trusted sources
5. **Avoid running as root** in installation scripts

## Maintainer Scripts

### Available Scripts

- `preinst` - Before installation
- `postinst` - After installation
- `prerm` - Before removal
- `postrm` - After removal

### Best Practices

1. **Be idempotent** - Can run multiple times safely
2. **Check for errors** - Don't ignore return codes
3. **Don't assume dependencies** - Check before using
4. **Be careful with conffiles** - Don't modify user changes
5. **Clean up properly** - Remove all package files in postrm

### Example postinst

```bash
#!/bin/sh
set -e

case "$1" in
    configure)
        # Create system user if needed
        if ! getent passwd myapp > /dev/null; then
            adduser --system --group myapp
        fi
        
        # Set permissions
        chown myapp:myapp /var/lib/myapp
        chmod 750 /var/lib/myapp
        ;;
esac

#DEBHELPER#

exit 0
```

## Documentation

### Include README

Place in `debian/package-name.README.Debian`:

```
Package-Name for Debian
========================

This package is configured for Debian/Ubuntu.

Configuration files: /etc/package-name/
Logs: /var/log/package-name/
Data: /var/lib/package-name/

For more information, see:
https://example.com/docs
```

### Man Pages

1. Create man page: `package-name.1`
2. Place in: `debian/package-name.manpages`
3. Format: Use `man` or `ronn` to generate

## Testing

### Before Release

1. **Build in clean environment**
   ```bash
   ubupkg build binary package/
   ```

2. **Run lintian**
   ```bash
   ubupkg check lintian package.deb --pedantic
   ```

3. **Test installation**
   ```bash
   sudo dpkg -i package.deb
   # Test functionality
   sudo apt-get remove package
   ```

4. **Check dependencies**
   ```bash
   ubupkg check depends package
   ```

5. **Verify removal**
   ```bash
   sudo apt-get purge package
   # Verify no files left behind
   ```

## Common Pitfalls

### 1. Hardcoded Paths
**Wrong:**
```makefile
install -m 755 myapp /usr/bin/myapp
```

**Right:**
```makefile
install -m 755 myapp $(DESTDIR)/usr/bin/myapp
```

### 2. Missing Dependencies
- Always test in minimal environment
- Use `${shlibs:Depends}` for libraries
- Declare all runtime dependencies

### 3. Wrong File Permissions
- Binaries: 755
- Libraries: 644
- Configs: 644 (or 640 for sensitive)
- Never: 777

### 4. Ignoring Errors
**Wrong:**
```bash
systemctl start myapp
```

**Right:**
```bash
systemctl start myapp || true
```

### 5. Modifying User Files
- Never overwrite user modifications
- Use conffiles for configuration
- Prompt before major changes

## Resources

- [Debian Policy Manual](https://www.debian.org/doc/debian-policy/)
- [Ubuntu Packaging Guide](https://packaging.ubuntu.com/html/)
- [Debian Developer's Reference](https://www.debian.org/doc/manuals/developers-reference/)
- [Debian New Maintainers' Guide](https://www.debian.org/doc/manuals/maint-guide/)

## Checklist

Before releasing a package, verify:

- [ ] All required files present (control, changelog, rules, copyright)
- [ ] debian/rules is executable
- [ ] Dependencies declared accurately
- [ ] License information complete
- [ ] Lintian passes with no errors
- [ ] Package installs correctly
- [ ] Package removes cleanly
- [ ] Documentation included
- [ ] Version number appropriate
- [ ] Changelog up to date
- [ ] Tested in clean environment
- [ ] Security considerations addressed
