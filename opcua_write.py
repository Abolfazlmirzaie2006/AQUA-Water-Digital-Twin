"""Build and validate a value-only OPC UA DataValue, avoiding timestamps."""

def value_only(value, variant_type):
    from asyncua import ua
    from asyncua.ua.ua_binary import struct_to_binary
    dv = ua.DataValue(ua.Variant(value, variant_type), None,
                      SourceTimestamp=None, ServerTimestamp=None)
    # Some releases normalize a missing status to Good in __post_init__.
    # Ensure it is absent rather than transmitted as a status field.
    if dv.StatusCode is not None:
        fields = dv.__dataclass_fields__
        name = 'StatusCode_' if 'StatusCode_' in fields else 'StatusCode'
        object.__setattr__(dv, name, None)
    # OPC UA binary DataValue encoding mask 0x01 means Value only.
    wire = struct_to_binary(dv)
    if not wire or wire[0] != 0x01:
        raise RuntimeError(f'Expected value-only DataValue, got mask {wire[:1].hex()}')
    return dv

async def write_value_only(node, value, variant_type):
    try:
        from asyncua import ua
        await node.write_attribute(ua.AttributeIds.Value, value_only(value, variant_type))
    except Exception as exc:
        raise RuntimeError(f'OPC UA write {node.nodeid}: {type(exc).__name__}: {exc}') from exc
