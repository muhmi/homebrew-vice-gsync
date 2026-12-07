class ViceGsync < Formula
  desc "Commodore emulator with smooth frame pacing and tunable SID audio"
  homepage "https://github.com/muhmi/vice-gsync"
  url "https://github.com/muhmi/vice-gsync/releases/download/v3.10-gsync-m0-rc4/vice-gsync-3.10-macos-arm64-2d63923.tar.gz"
  version "3.10-gsync-m0-rc4"
  sha256 "57e544f9fc07aa5942d4a5f49104fb5ac152257f5221f91422ef6ad78fd922e1"
  license "GPL-2.0-or-later"

  depends_on arch: :arm64
  depends_on macos: :tahoe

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

  post_install_steps do
    run "/usr/bin/codesign",
        args:           ["--force", "--deep", "--sign", "-", "{{libexec}}/VICE.app"],
        writable_paths: ["libexec/VICE.app"]
  end

  test do
    assert_match "-help", shell_output("#{bin}/vice-gsync --console --help")
    system "/usr/bin/codesign", "--verify", "--deep", "--strict", libexec/"VICE.app"
    refute_match "com.apple.quarantine", shell_output("/usr/bin/xattr -lr #{libexec}")
  end
end
