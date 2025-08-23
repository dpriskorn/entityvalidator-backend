# Deployment
First stop, build and then start
* `$ toolforge webservice buildservice stop`
* `$ toolforge build start --use-latest-versions https://github.com/dpriskorn/entityvalidator-backend.git`
* `$ toolforge webservice buildservice restart --mount=none`

## Debug
* `$ webservice logs -f` 
