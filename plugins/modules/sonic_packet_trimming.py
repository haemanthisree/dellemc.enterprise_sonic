#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for sonic_packet_trimming
"""

from __future__ import absolute_import, division, print_function
__metaclass__ = type

DOCUMENTATION = """
---
module: sonic_packet_trimming
version_added: "4.2.0"
notes:
  - Tested against Enterprise SONiC Distribution by Dell Technologies.
  - Supports C(check_mode).
  - Packet trimming must be supported by the platform; otherwise the device rejects the configuration.
  - Packets are trimmed only on queues whose buffer profile has its packet discard action set to C(trim)
    (see the I(packet_discard_action) option of M(dellemc.enterprise_sonic.sonic_qos_buffer)).
  - The C(from-tc) DSCP value and the C(dynamic) queue index are accepted only when the platform supports
    the corresponding resolution mode.
short_description: Manage global packet trimming configuration on SONiC
description:
  - This module provides configuration management of the global packet trimming
    parameters for devices running SONiC.
author: "Haemanthi Sree K R (@haemanthisree)"
options:
  config:
    description:
      - Global packet trimming configuration.
    type: dict
    suboptions:
      size:
        description:
          - Size in bytes to which an eligible packet is trimmed.
          - The range is from 0 to 4294967295.
        type: int
      dscp_value:
        description:
          - DSCP value assigned to a packet after trimming.
          - Specify a value from 0 to 63, or C(from-tc) to derive the DSCP value from I(tc_value)
            through the TC to DSCP map of the egress port.
        type: str
      tc_value:
        description:
          - Traffic class used to derive the DSCP value of a trimmed packet when I(dscp_value) is C(from-tc).
          - The range is from 0 to 255.
        type: int
      queue_index:
        description:
          - Queue used to transmit a packet after trimming.
          - Specify a value from 0 to 255, or C(dynamic) to map the queue from the DSCP value of the trimmed packet.
        type: str
  state:
    description:
      - The state of the configuration after module completion.
      - C(merged) - Merges provided packet trimming configuration with on-device configuration.
      - C(replaced) - Replaces on-device packet trimming configuration with the provided configuration.
      - C(overridden) - Overrides on-device packet trimming configuration with the provided configuration.
      - C(deleted) - Deletes on-device packet trimming configuration. Without I(config) all of it is deleted;
        otherwise the specified attributes are deleted when their value matches the configured value.
    type: str
    choices: ['merged', 'deleted', 'replaced', 'overridden']
    default: merged
"""

EXAMPLES = """
# Using "merged" state
#
# Before state:
# -------------
#
# sonic# show running-configuration | grep switch-trimming
# sonic#

- name: Merge packet trimming configuration
  dellemc.enterprise_sonic.sonic_packet_trimming:
    config:
      size: 256
      dscp_value: '10'
      queue_index: '5'
    state: merged

# After state:
# ------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming size 256
# switch-trimming dscp 10
# switch-trimming queue 5


# Using "replaced" state
#
# Before state:
# -------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming size 256
# switch-trimming dscp 10
# switch-trimming queue 5

- name: Replace packet trimming configuration
  dellemc.enterprise_sonic.sonic_packet_trimming:
    config:
      size: 128
      dscp_value: from-tc
      tc_value: 3
      queue_index: dynamic
    state: replaced

# After state:
# ------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming size 128
# switch-trimming dscp from-tc
# switch-trimming tc 3
# switch-trimming queue dynamic


# Using "overridden" state
#
# Before state:
# -------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming size 128
# switch-trimming dscp from-tc
# switch-trimming tc 3
# switch-trimming queue dynamic

- name: Override packet trimming configuration
  dellemc.enterprise_sonic.sonic_packet_trimming:
    config:
      dscp_value: '20'
    state: overridden

# After state:
# ------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming dscp 20


# Using "deleted" state
#
# Before state:
# -------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming size 256
# switch-trimming dscp 10
# switch-trimming queue 5

- name: Delete specific packet trimming attributes
  dellemc.enterprise_sonic.sonic_packet_trimming:
    config:
      size: 256
      queue_index: '5'
    state: deleted

# After state:
# ------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming dscp 10


# Using "deleted" state
#
# Before state:
# -------------
#
# sonic# show running-configuration | grep switch-trimming
# switch-trimming dscp 10

- name: Delete all packet trimming configuration
  dellemc.enterprise_sonic.sonic_packet_trimming:
    config:
    state: deleted

# After state:
# ------------
#
# sonic# show running-configuration | grep switch-trimming
# sonic#
"""

RETURN = """
before:
  description: The configuration prior to the module invocation.
  returned: always
  type: dict
after:
  description: The configuration resulting from module invocation.
  returned: when changed
  type: dict
after_generated:
  description: The generated configuration from module invocation.
  returned: when C(check_mode)
  type: dict
commands:
  description: The set of commands pushed to the remote device.
  returned: always
  type: list
  sample: ['command 1', 'command 2', 'command 3']
"""


from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.argspec.packet_trimming.packet_trimming import (
    Packet_trimmingArgs
)
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.config.packet_trimming.packet_trimming import (
    Packet_trimming
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(argument_spec=Packet_trimmingArgs.argument_spec,
                           supports_check_mode=True)

    result = Packet_trimming(module).execute_module()
    module.exit_json(**result)


if __name__ == '__main__':
    main()
