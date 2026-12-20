# rattle-boot

Project generator for Rattle applications: one command creates a small web application wired to the community libraries, with configuration defaults. **Unofficial and experimental**; not affiliated with Anthropic.

```sh
git clone https://github.com/rattle-tools/rattle-boot && export PATH="$PWD/rattle-boot/bin:$PATH"
rattle-boot doctor                      # checks docker, git, python3, rattle-package
rattle-boot new my-app && cd my-app
rattle-package build --unproved -o target/app.bin      # resolves the libraries from the public registry
./target/app.bin                                       # http://127.0.0.1:8080/  /health  /hello/NAME
APP_SERVER_PORT=9000 ./target/app.bin                  # config/application.toml, then APP_<SECTION>_<KEY> variables
```

## What it generates
`Rattle.toml` (registry + [rattle-core](https://github.com/rattle-tools/rattle-core), [rattle-web](https://github.com/rattle-tools/rattle-web), [rattle-http](https://github.com/rattle-tools/rattle-http), [rattle-log](https://github.com/rattle-tools/rattle-log)), `config/application.toml` (documented defaults), `src/main.rs` (the whole wiring: config -> lifecycle component that binds the socket -> router -> server; access log; security headers), `README.md`, `.gitignore`.
Nothing is hidden behind a framework: the generated `main.rs` is ordinary code you are meant to edit.

## Status (what was actually run)
| Part | State | Evidence |
|---|---|---|
| `rattle-boot new` | implemented | 8 unit tests: files, parseable manifest and config, every setting used by the code exists in the config, invalid names, existing directories never overwritten, registry value cannot inject TOML |
| generated application | builds and runs | `tests/e2e.sh` generates an app, builds it against the **public registry** in the `0.2.0-full` image, runs it and makes real HTTP requests (`/health`, `/hello/Ada`, 404); it passed on 2026-12-20. It needs Docker, network and rattle-package, so CI here only runs the unit tests. |
| `rattle-boot doctor` | implemented | not unit-tested (it inspects the machine) |
| proofs | **none claimed** | the application is Rust-dialect code: a proved build shows memory safety only |
| **not provided** | other project kinds (library, CLI, database-backed, authenticated), "dependency assembly" beyond the fixed list above, database or security wiring, hot reload, project upgrades. The access log does not see requests that match no route (404/405) because middleware runs after routing. The server is sequential, has no TLS and **must not be exposed to the internet**. | – |

## Develop
```sh
python3 -m unittest discover -s tests -t .      # no Docker needed
tests/e2e.sh                                    # Docker + network + rattle-package
```
Unofficial community project; Apache-2.0 (LICENSE, NOTICE).
