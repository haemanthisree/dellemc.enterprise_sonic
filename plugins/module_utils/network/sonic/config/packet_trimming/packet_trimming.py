#
# -*- coding: utf-8 -*-
# Copyright 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
"""
The sonic_packet_trimming class
It is in this file where the current configuration (as dict)
is compared to the provided configuration (as dict) and the command set
necessary to bring the current configuration to it's desired end-state is
created
"""
from __future__ import absolute_import, division, print_function
__metaclass__ = type

from ansible.module_utils.connection import ConnectionError
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.cfg.base import (
    ConfigBase,
)
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.facts.facts import Facts
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.utils.utils import (
    remove_empties,
    update_states
)
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.sonic import (
    edit_config,
    to_request
)
from ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.utils.formatted_diff_utils import (
    get_formatted_config_diff
)

TRIMMING_GLOBAL_PATH = 'data/sonic-trimming:sonic-trimming/SWITCH_TRIMMING/GLOBAL'
PATCH = 'patch'
DELETE = 'delete'

TRIMMING_FIELDS = ('size', 'dscp_value', 'tc_value', 'queue_index')
# Option -> (maximum numeric value, keyword alternative)
RANGES = {'size': (4294967295, None), 'dscp_value': (63, 'from-tc'), 'tc_value': (255, None), 'queue_index': (255, 'dynamic')}


class Packet_trimming(ConfigBase):
    """
    The sonic_packet_trimming class
    """

    gather_subset = [
        '!all',
        '!min',
    ]

    gather_network_resources = [
        'packet_trimming',
    ]

    def __init__(self, module):
        super(Packet_trimming, self).__init__(module)

    def get_packet_trimming_facts(self):
        """ Get the 'facts' (the current configuration)

        :rtype: A dictionary
        :returns: The current configuration as a dictionary
        """
        facts, _warnings = Facts(self._module).get_facts(self.gather_subset, self.gather_network_resources)
        packet_trimming_facts = facts['ansible_network_resources'].get('packet_trimming')
        if not packet_trimming_facts:
            return {}
        return packet_trimming_facts

    def execute_module(self):
        """ Execute the module

        :rtype: A dictionary
        :returns: The result from module execution
        """
        result = {'changed': False}

        existing_packet_trimming_facts = self.get_packet_trimming_facts()
        commands, requests, new_config = self.set_config(existing_packet_trimming_facts)
        if commands and requests:
            if not self._module.check_mode:
                try:
                    edit_config(self._module, to_request(self._module, requests))
                except ConnectionError as exc:
                    self._module.fail_json(msg=str(exc), code=exc.code)
            result['changed'] = True
        result['commands'] = commands
        result['before'] = existing_packet_trimming_facts
        old_config = existing_packet_trimming_facts

        if self._module.check_mode:
            result['after_generated'] = new_config
        else:
            new_config = self.get_packet_trimming_facts()
            if result['changed']:
                result['after'] = new_config
        if self._module._diff:
            result['diff'] = get_formatted_config_diff(old_config, new_config, self._module._verbosity)

        return result

    def set_config(self, existing_packet_trimming_facts):
        """ Collect the configuration from the args passed to the module,
            collect the current configuration (as a dict from facts)

        :rtype: A tuple
        :returns: the commands, the requests and the resulting configuration
        """
        want = self.normalize(remove_empties(self._module.params['config']) or {})
        have = existing_packet_trimming_facts
        state = self._module.params['state']

        if state == 'merged':
            target = dict(have, **want)
        elif state in ('replaced', 'overridden'):
            target = want
        elif want:
            target = dict((key, value) for key, value in have.items() if want.get(key) != value)
        else:
            target = {}

        removed = dict((key, value) for key, value in have.items() if key not in target)
        added = dict((key, value) for key, value in target.items() if have.get(key) != value)
        commands = []
        if removed:
            commands.extend(update_states(removed, 'deleted'))
        if added:
            commands.extend(update_states(added, state))
        return commands, self.get_requests(removed, added, target), target

    def normalize(self, config):
        """Validate the option values and return them in the format reported by the device"""
        for option, (maximum, keyword) in RANGES.items():
            value = config.get(option)
            if value is None:
                continue
            text = str(value).strip().lower()
            if keyword and text == keyword:
                config[option] = keyword
                continue
            if not text.isdigit() or int(text) > maximum:
                expected = '0-%d' % maximum + (" or '%s'" % keyword if keyword else '')
                self._module.fail_json(msg="Invalid %s '%s': expected %s" % (option, value, expected))
            config[option] = str(int(text)) if keyword else int(text)
        return config

    @staticmethod
    def get_requests(removed, added, target):
        """Return the REST requests that remove and then add/change the global trimming attributes"""
        requests = []
        if removed and not target:
            requests.append({'path': TRIMMING_GLOBAL_PATH, 'method': DELETE})
        else:
            for field in TRIMMING_FIELDS:
                if field in removed:
                    requests.append({'path': TRIMMING_GLOBAL_PATH + '/' + field, 'method': DELETE})
        if added:
            payload = dict((field, int(value) if str(value).isdigit() else value) for field, value in added.items())
            requests.append({'path': TRIMMING_GLOBAL_PATH, 'method': PATCH, 'data': {'sonic-trimming:GLOBAL': payload}})
        return requests
