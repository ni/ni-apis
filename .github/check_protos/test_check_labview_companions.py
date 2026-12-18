"""Regression tests for the LabVIEW companion field-label exception."""

import unittest

from google.protobuf import descriptor_pb2

from _check_labview_companions import _compare_messages


def repeated_companion_errors(message_name: str, field_name: str, number: int) -> list[str]:
    canonical = descriptor_pb2.DescriptorProto(name=message_name.rsplit(".", 1)[-1])
    canonical.field.add(
        name=field_name,
        number=number,
        label=descriptor_pb2.FieldDescriptorProto.LABEL_OPTIONAL,
        type=descriptor_pb2.FieldDescriptorProto.TYPE_MESSAGE,
        type_name=".ni.measurements.data.v2.MeasurementValue",
    )
    companion = descriptor_pb2.DescriptorProto()
    companion.CopyFrom(canonical)
    companion.field[0].label = descriptor_pb2.FieldDescriptorProto.LABEL_REPEATED
    return _compare_messages(message_name, canonical, companion)


class RepeatedPresenceTests(unittest.TestCase):
    def test_measurement_limits_can_be_repeated(self):
        for field_name, number in (("upper_limit", 8), ("lower_limit", 9)):
            with self.subTest(field=field_name):
                self.assertEqual(
                    [],
                    repeated_companion_errors(".ni.measurements.data.v2.Measurement", field_name, number),
                )

    def test_required_measurement_value_cannot_be_repeated(self):
        errors = repeated_companion_errors(".ni.measurements.data.v2.Measurement", "value", 6)
        self.assertEqual(1, len(errors))
        self.assertIn(".ni.measurements.data.v2.Measurement.value = 6", errors[0])

    def test_same_field_name_on_other_messages_cannot_be_repeated(self):
        errors = repeated_companion_errors(".ni.measurements.data.v2.ReadMeasurementValuesResponse", "upper_limit", 2)
        self.assertEqual(1, len(errors))
        self.assertIn(".ni.measurements.data.v2.ReadMeasurementValuesResponse.upper_limit = 2", errors[0])


if __name__ == "__main__":
    unittest.main()
