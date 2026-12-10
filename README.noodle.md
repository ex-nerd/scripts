# OpenNoodle

Many of the scripts in this repository help in managing my
[Noodle Gallery](https://opennoodle.de/) gallery. As such, this repo includes a
client library partially generated from the Swagger config in the OpenNoodle git
repository.

## Config File

I maintain more than one gallery, so I designed the config file to accommodate multiple profiles.

```yaml
profile1:
  url: "https:// your gallery URL here"
  key: "API key via https://docs.opennoodle.de/features/command-line-interface#obtain-the-api-key"
profile2:
  url: "https:// second URL here"
  key: "second API key"
```

## Environment Variables

You can use the following environment variables to override the default config file behavior:

- `NOODLE_CONFIG_PATH`
  - Path to the config file.
  - If unset, the following paths will be checked in order:
    - `$CWD/.noodle-config.yml`
    - `$HOME/.noodle-config.yml`
- `NOODLE_PROFILE`
  - Use this variable to specify a preferred profile name instead of defaulting to
    to using the first profile listed in the config file.

Or bypass it entirely by providing URL and API key separately. _Note: the
library will throw an error if you try to use both config file and url/key
variables._

- `NOODLE_URL`
  - URL for your Noodle Gallery server
- `NOODLE_KEY`
  - API key for your server ([instructions here](https://docs.opennoodle.de/features/command-line-interface#obtain-the-api-key))

## Updating

Updating the generated models and methods is as simple as running the following command:

```bash
mise run sync-noodle-api
```

This runs the `tasks/sync_noodle_sdk.py` script, which connects to your configured Noodle
Gallery server to find its version, and then generates the appropriate configuration for
your own API usage.
