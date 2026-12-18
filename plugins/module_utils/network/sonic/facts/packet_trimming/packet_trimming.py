#
# -*- coding: utf-8 -*-
# Copyright 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
The sonic packet_trimming fact class
It is in this file the configuration is collected from the device
for a given resource, parsed, and the facts tree is populated
based on the configuration.
"""
from __future__ import absolute_import, division, print_function
__metaclass__ = type

from copy import deepcopy
from ansible.module_utils.connection import ConnectionError
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common import (
    utils,
)
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.utils.utils import (
    remove_empties
)
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.argspec.packet_trimming.packet_trimming import (
    Packet_trimmingArgs
)
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.sonic import (
    to_request,
    edit_config
)

TRIMMING_GLOBAL_PATH = 'data/sonic-trimming:sonic-trimming/SWITCH_TRIMMING/GLOBAL'
# The module options use the sonic-trimming leaf names
TRIMMING_FIELDS = ('size', 'dscp_value', 'tc_value', 'queue_index')


class Packet_trimmingFacts(object):
    """ The sonic packet_trimming fact class
    """

    def __init__(self, module, subspec='config', options='options'):
        self._module = module
        self.argument_spec = Packet_trimmingArgs.argument_spec
        spec = deepcopy(self.argument_spec)
        if subspec:
            if options:
                facts_argument_spec = spec[subspec][options]
            else:
                facts_argument_spec = spec[subspec]
        else:
            facts_argument_spec = spec

        self.generated_spec = utils.generate_dict(facts_argument_spec)

    def populate_facts(self, connection, ansible_facts, data=None):
        """ Populate the facts for packet_trimming
        :param connection: the device connection
        :param ansible_facts: Facts dictionary
        :param data: previously collected conf
        :rtype: dictionary
        :returns: facts
        """
        if not data:
            data = self.get_config(self._module)
        facts = {}
        if data:
            params = utils.validate_config(self.argument_spec, {'config': data})
            facts['packet_trimming'] = remove_empties(params['config'])
        ansible_facts['ansible_network_resources'].update(facts)
        return ansible_facts

    @staticmethod
    def get_config(module):
        """Return the global packet trimming configuration in the argspec format ({} if not configured)"""
        request = {'path': TRIMMING_GLOBAL_PATH, 'method': 'get'}
        try:
            response = edit_config(module, to_request(module, request))
        except ConnectionError as exc:
            if 'Resource not found' in str(exc) or getattr(exc, 'code', None) == 404:
                return {}
            module.fail_json(msg=str(exc), code=exc.code)

        cfg = {}
        if response and len(response[0]) > 1 and isinstance(response[0][1], dict):
            cfg = response[0][1].get('sonic-trimming:GLOBAL') or {}

        data = dict((field, cfg[field]) for field in TRIMMING_FIELDS if cfg.get(field) is not None)
        # dscp_value and queue_index are unions (number or keyword); the device returns them as strings
        for option in ('dscp_value', 'queue_index'):
            if option in data:
                data[option] = str(data[option])
        return data
