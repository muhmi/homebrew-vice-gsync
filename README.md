# homebrew-vice-gsync

Homebrew tap for vice-gsync.

## Install

Apple Silicon macOS Tahoe or newer:

```sh
brew tap muhmi/vice-gsync
brew trust muhmi/vice-gsync
brew install vice-gsync
vice-gsync --console --help
vice-gsync
```

`x64sc-gsync` and `vsid-gsync` select the fork without replacing another VICE installation.
The formula installs the release's bundled application into the Cellar and
ad-hoc signs it after Homebrew adjusts its bundled library install names.

Unlike casks, formula downloads do not acquire Homebrew's quarantine attribute
([Homebrew source](https://github.com/Homebrew/brew/blob/HEAD/Library/Homebrew/cask/download.rb)).
This avoids the downloaded-app Gatekeeper path without a Developer ID or
notarization. It does not grant macOS privacy permissions: accessing protected
folders or optional devices may still require consent. Headless checks do not
verify every GUI permission path.

The tap checks published releases on a five-minute schedule from a Linux runner;
prereleases are included. GitHub may delay scheduled runs. Its `Update formula`
workflow exits without downloading when the formula already names the newest
release, and otherwise verifies the asset's SHA256 against GitHub's digest before
committing. The release workflow in vice-gsync smoke-tests the macOS package.
Draft releases are excluded. `brew update && brew upgrade vice-gsync` installs
an update.

```sh
brew uninstall vice-gsync
brew untrust muhmi/vice-gsync
brew untap muhmi/vice-gsync
```
