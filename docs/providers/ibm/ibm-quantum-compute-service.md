# Sample configurations for IBM Quantum Compute Service

Three files set up one IBM Quantum Compute Service backend (`ibm_chigago` here): the site's QRMI definitions, the Slurm HRES resource, and one credential file per user. The resource name must be the same in all three. For the steps around them (slurm.conf, the TaskProlog, creating the user directories), see the [README](../../README.md).

## /etc/slurm/qrmi_config.json (the site definitions)

Needed at the same path on the controller and on every compute node. The site's API key is only used to check each backend's status; jobs use each user's own key.

All variable names for `ibm-quantum-compute-service` start with `QRMI_IBM_QCS_`. A name with another prefix is ignored without an error.

```json
    {
      "name": "ibm_chigago",
      "type": "ibm-quantum-compute-service",
      "environment": {
        "QRMI_IBM_QCS_ENDPOINT": "<IBM Quantum Compute Service API endpoint for this site>",
        "QRMI_IBM_QCS_IAM_ENDPOINT": "<IAM endpoint for this site>",
        "QRMI_IBM_QCS_IAM_APIKEY": "<IAM API key for this site>",
        "QRMI_IBM_QCS_SERVICE_CRN": "<CRN of the service instance used to check each backend's status>>"
      }
    },
```

## /etc/slurm/resources.yaml

`user_keys` is the default for this type (API key and service CRN). Both are required (the default for `user_required`): a user file without one of them holds the job with the missing key as its reason, before the job runs, instead of failing later in the job. To run jobs on the site's service instance unless a user sets their own, set `user_required` to `QRMI_IBM_QCS_IAM_APIKEY` only: the CRN is then optional and falls back to the site's.

```yaml
- resource: ibm_chicago         # must be the first key; = backend name
  mode: MODE_1                  # enough on ONE overlapping layer
  disable_hres: false           # true = backend off, jobs pend (HRESDisabled)
  plugin:
    type: hres/lua              # only hres/lua exists for now
    config:                     # handed to the plugin as-is (visible to users)
      - name: path              # required by hres/lua
        value: /etc/slurm/qrmi_hres.lua  # for 1st test /etc/slurm/hres_trace.lua
      - name: qrmi_config       # QRMI resource definitions (controller + nodes)
        value: /etc/slurm/qrmi_config.json
      - name: user_config       # default /shared/qrmi/%u/config.json
        value: /qrmi-creds/%u/config.json
      - name: user_keys         # keys taken from the user's file (the default for this type)
        value: QRMI_IBM_QCS_IAM_APIKEY,QRMI_IBM_QCS_SERVICE_CRN
      - name: user_required     # missing ones hold the job; default: all of user_keys
        value: QRMI_IBM_QCS_IAM_APIKEY,QRMI_IBM_QCS_SERVICE_CRN
    maintenance_cycle: 10       # also performs deferred releases; keep it short
    maintenance_timeout: 10     # seconds before a slow call is logged; default 3
  layers:
    - layer_name: all           # no whitespace or , ; | : = ( ) *
      nodes:
        - "c[1-2]"
      count: 1                  # concurrent jobs on this backend; -1 = unlimited
      disable_layer: false      # true = this layer is not allocated from
```

## /qrmi-creds/%u/config.json (the user definitions)

One file per user, in the same format as `qrmi_config.json`. Only the keys in `user_keys` are read from it; other keys are ignored. Create the directory with `qrmi_user_dir.sh <user>` (owner the user, group slurm, mode 2750); the file must be owned by the user and not writable by group or others (e.g. 640). `/qrmi-creds` is the path on the container cluster; the default is `/shared/qrmi/%u/config.json`.

```json
{
  "resources": [
    {
      "name": "test_heron",
      "type": "ibm-quantum-system",
      "environment": {
        "QRMI_IBM_QCS_IAM_APIKEY": "<IAM API key for this user>",
        "QRMI_IBM_QCS_SERVICE_CRN": "<CRN of the service instance this user's jobs run on>"
      }
    }
  ]
}
```
