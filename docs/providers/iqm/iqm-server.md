# Sample configurations for IQM Resonance

Three files set up one IQM backend (`garnet(mock)` here): the site's QRMI definitions, the Slurm HRES resource, and one credential file per user. The resource name must be the same in all three. For the steps around them (slurm.conf, the TaskProlog, creating the user directories), see the [README](../../README.md).

## /etc/slurm/qrmi_config.json (the site definitions)

Needed at the same path on the controller and on every compute node. The site's token is only used to check each backend's status; jobs use each user's own token.

One entry of the `resources` array:

```json
    {
      "name": "garnet_mock",
      "type": "iqm-server",
      "environment": {
        "QRMI_IQM_ISA_ENDPOINT": "https://resonance.meetiqm.com",
        "QRMI_IQM_ISA_TOKEN": "<IQM Resonance API token used to check each backend's status>"
      }
    },
```

## /etc/slurm/resources.yaml

The Slurm resource and the QRMI resource have different names here: users request `garnet` (`--resources=garnet`), and `qrmi_resource` maps it to the QRMI resource `garnet_mock`. `qrmi_config.json` and each user's file use the QRMI name, `garnet_mock`.

The plugin has no default user keys for IQM, so `user_keys` must be set. `QRMI_IQM_ISA_TOKEN` is the only one, and it is required (the default for `user_required`): QRMI needs it to create the resource, so a user file without it holds the job with the missing key as its reason.

```yaml
- resource: garnet              # must be the first key; what users request
  mode: MODE_1                  # enough on ONE overlapping layer
  disable_hres: false           # true = backend off, jobs pend (HRESDisabled)
  plugin:
    type: hres/lua              # only hres/lua exists for now
    config:                     # handed to the plugin as-is (visible to users)
      - name: path              # required by hres/lua
        value: /etc/slurm/qrmi_hres.lua  # for 1st test /etc/slurm/hres_trace.lua
      - name: qrmi_config       # QRMI resource definitions (controller + nodes)
        value: /etc/slurm/qrmi_config.json
      - name: qrmi_resource     # QRMI name, default = this resource name
        value: garnet_mock
      - name: user_config       # default /shared/qrmi/%u/config.json
        value: /qrmi-creds/%u/config.json
      - name: user_keys         # keys taken from the user's file
        value: QRMI_IQM_ISA_TOKEN
      - name: user_required     # missing ones hold the job; default: all of user_keys
        value: QRMI_IQM_ISA_TOKEN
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
      "name": "garnet_mock",
      "type": "iqm-server",
      "environment": {
        "QRMI_IQM_ISA_TOKEN": "<IQM Resonance API token for this user>"
      }
    }
  ]
}
```
