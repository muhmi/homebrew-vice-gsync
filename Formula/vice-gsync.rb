class ViceGsync < Formula
  desc "Commodore emulator with smooth frame pacing and tunable SID audio"
  homepage "https://github.com/muhmi/vice-gsync"
  url "https://github.com/muhmi/vice-gsync/releases/download/brew-tap-test-20261202/vice-gsync-3.10-macos-arm64-fe9b875.tar.gz"
  version "3.10-gsync-m0-rc2"
  sha256 "b506093ea65ae036f42db8a3c949339fa49458d641eeefea1e05667dbf025c1d"
  license "GPL-2.0-or-later"

  depends_on arch: :arm64
  depends_on macos: :monterey

  def install
    app = Dir["**/VICE.app"].fetch(0)
    libexec.install app
    %w[x64sc vsid].each do |program|
      (bin/"#{program}-gsync").write <<~SH
        #!/bin/bash
        export VICE_INITIAL_CWD="$PWD"
        export PROGRAM="#{program}"
        exec "#{libexec}/VICE.app/Contents/Resources/VICE.sh" "$@"
      SH
    end
    bin.install_symlink "x64sc-gsync" => "vice-gsync"
  end

  def post_install
    system "/usr/bin/codesign", "--force", "--deep", "--sign", "-", libexec/"VICE.app"
  end

  test do
    assert_match "VICE", shell_output("#{bin}/vice-gsync --console --version")
    assert_match "-help", shell_output("#{bin}/vice-gsync --console --help")
    system "/usr/bin/codesign", "--verify", "--deep", "--strict", libexec/"VICE.app"
    refute_match "com.apple.quarantine", shell_output("/usr/bin/xattr -lr #{libexec}")
  end
end
