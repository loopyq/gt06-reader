# GT06 packet reader

Decode short GT06 frames offline with Python and no extra packages.

[Русский](README.ru.md)

Python 3.12. Docker Compose is optional.

Offline subset only. No checksum verification, live listener, response generation or device-specific fallbacks. Treat decoded locations and device IDs as private.

### Test without Docker

```sh
python -m unittest -v
```


## Release status

Initial open-source preview. Local checks passed. CI configuration is provided as a template. Production deployment and live external integrations have not been verified.
