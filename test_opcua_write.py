import unittest
from unittest.mock import AsyncMock
from asyncua import ua
from asyncua.ua.ua_binary import struct_to_binary
from opcua_write import value_only, write_value_only

class TestValueOnly(unittest.IsolatedAsyncioTestCase):
    def test_wire_encoding(self):
        for value, typ in [(60., ua.VariantType.Float), (1, ua.VariantType.Int16), (True, ua.VariantType.Boolean)]:
            with self.subTest(typ=typ):
                dv = value_only(value, typ)
                self.assertEqual(struct_to_binary(dv)[0], 1)
                self.assertEqual(dv.Value.Value, value)
                self.assertEqual(dv.Value.VariantType, typ)
                self.assertIsNone(dv.StatusCode)
                self.assertIsNone(dv.SourceTimestamp)
                self.assertIsNone(dv.ServerTimestamp)

    async def test_direct_write(self):
        node = AsyncMock()
        await write_value_only(node, 20., ua.VariantType.Float)
        attr, dv = node.write_attribute.call_args.args
        self.assertEqual(attr, ua.AttributeIds.Value)
        self.assertEqual(struct_to_binary(dv)[0], 1)
