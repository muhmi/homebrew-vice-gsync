class ViceGsync < Formula
  desc "Commodore emulator with smooth frame pacing and tunable SID audio"
  homepage "https://github.com/muhmi/vice-gsync"
  url "https://github.com/muhmi/vice-gsync/releases/download/v3.10-gsync-m0-rc1/vice-gsync-3.10-macos-arm64-1c7b332.dmg"
  version "3.10-gsync-m0-rc1"
  sha256 "f93a88a1cd8fe17252f10383f4c0cf99f99b0241e48949eb5b42f8dc1a89ffd4"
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

  test do
    assert_match "VICE", shell_output("#{bin}/vice-gsync --console --version")
    assert_match "-help", shell_output("#{bin}/vice-gsync --console --help")
    system "/usr/bin/codesign", "--verify", "--deep", "--strict", libexec/"VICE.app"
    refute_match "com.apple.quarantine", shell_output("/usr/bin/xattr -lr #{libexec}")
  end
end
