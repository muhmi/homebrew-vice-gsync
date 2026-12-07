# rc5 tap update returned rc4

After rc5 was published, two immediate updater runs selected rc4. The response
bodies and headers were not preserved, so the historical cause remained unproven.
Later API requests returned rc5 first. Both its commit creation timestamp and
publication timestamp were newer than rc4's, which did not support a timestamp
inversion explanation. The public endpoint advertised `Cache-Control: public,
max-age=60, s-maxage=60`; this permitted caching but did not prove a stale response.

The [release-list API](https://docs.github.com/en/rest/releases/releases#list-releases)
does not document an ordering contract. `bin/bump.py` selects the greatest
`(published_at, id)` across authenticated, paginated responses and logs response
cache headers and request IDs. Prereleases remain eligible; draft releases and
`brew-tap-test-` releases are excluded. `bin/test_bump.py` checks selection against
out-of-order lists and conflicting creation timestamps.

`.github/workflows/update.yml` installs the candidate formula and runs
`bin/check_install.py` before committing, including when metadata is unchanged.
The rc5 binary reports `VICE 3.10`, without its release suffix. Installation
identity comes from the formula version, asset URL and verified SHA256, together
with the installed binary's headless version check.
