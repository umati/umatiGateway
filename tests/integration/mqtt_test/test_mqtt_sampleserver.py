"""
SPDX-License-Identifier: Apache-2.0
Copyright (c) 2025 Sebastian Friedl FVA GmbH - interop4x. All rights reserved.
"""

import json
import os
import threading
import time
import unittest
from typing import Any, Optional

import jsonschema
import paho.mqtt.client as mqtt


class TestMqttSampleServer(unittest.TestCase):
    """Class representing a Testcase"""

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    @classmethod
    def setUpClass(cls) -> None:
        """
        A class method called before tests in an individual class are run.
        Here we establish the MQTT client connection.
        """
        ret = None
        for i in range(0, 120):
            try:
                ret = cls.client.connect("localhost", 1883, 60)
            except ConnectionRefusedError:
                print(f"Try to  connect to mqtt broker {i} times")
                time.sleep(1)
        assert ret == 0

    @classmethod
    def tearDownClass(cls) -> None:
        """
        A class method called after all tests in an individual class have run.
        Here we disconnect the MQTT client connection.
        """
        ret = cls.client.disconnect()
        assert ret == 0

    def test_client_online_status(self):
        """Tests if the client online status message is as expected."""
        received_msg = self.receive_message("umati/v2/umati/mqtt_test/clientOnline")
        self.assertEqual(received_msg, b"1")

    def test_basemachinetool(self) -> None:
        """
        This test function test if the BaseMachineTool is send correct to the mqtt broker
        """
        # Use the helper method to receive the message as JSON
        # pylint: disable=line-too-long
        topic = "umati/v2/umati/mqtt_test/MachineToolType/nsu=http_3A_2F_2Fexample.com_2FBasicMachineTool_2F;i=66382"
        json_msg = self.receive_message_as_json(topic)

        # Load the JSON schema from a file.
        with open(
            "schemas/SampleServer/BaseMachineTool.json", "r", encoding="utf-8"
        ) as f:
            schema = json.load(f)

        # Validate the received message against the JSON schema.
        # In case of validation errors, the jsonschema.validate() function will raise an exception.
        try:
            jsonschema.validate(instance=json_msg, schema=schema)
        except jsonschema.exceptions.ValidationError as e:
            print(e)
            self.fail(f"Message is of {topic} is not correct!")

    def test_fullmachinetool(self) -> None:
        """
        This test function test if the FullMachineTool is send correct to the mqtt broker
        """
        # Use the helper method to receive the message as JSON
        # pylint: disable=line-too-long
        topic = "umati/v2/umati/mqtt_test/MachineToolType/nsu=http_3A_2F_2Fexample.com_2FFullMachineTool_2F;i=66382"
        json_msg = self.receive_message_as_json(topic)

        # Load the JSON schema from a file.
        # you can use https://codebeautify.org/json-to-json-schema-generator
        # to generate a schema from a example json
        with open(
            "schemas/SampleServer/FullMachineTool.json", "r", encoding="utf-8"
        ) as f:
            schema = json.load(f)

        # Validate the received message against the JSON schema.
        # In case of validation errors, the jsonschema.validate() function will raise an exception.
        try:
            jsonschema.validate(instance=json_msg, schema=schema)
        except jsonschema.exceptions.ValidationError as e:
            print(e)
            self.fail(f"Message is of {topic} is not correct!")

    def test_pubsub_nuget_data_and_metadata(self) -> None:
        """Verify that the official PubSub publisher emits JSON data and metadata."""
        # pylint: disable=too-many-locals
        if os.getenv("TEST_NUGET_PUBSUB") != "1":
            self.skipTest("NuGet PubSub integration test not enabled")

        # Dedicated client: do not alter the V2 test client's callbacks.
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        connected = threading.Event()
        subscribed = threading.Event()
        completed = threading.Event()
        lock = threading.Lock()

        messages: dict[str, bytes] = {}
        errors: list[str] = []
        topic_filter = "opcua/umati/v3/json/#"

        def on_connect(client, userdata, flags, reason_code, properties):
            # pylint: disable=unused-argument
            if reason_code.is_failure:
                errors.append(f"Connection failed: {reason_code}")
                connected.set()
                return

            result, _ = client.subscribe(topic_filter)
            if result != mqtt.MQTT_ERR_SUCCESS:
                errors.append(f"Subscription failed: {result}")
            connected.set()

        def on_subscribe(client, userdata, mid, reason_codes, properties):
            # pylint: disable=unused-argument
            if any(code.is_failure for code in reason_codes):
                errors.append("V3 subscription rejected")
            subscribed.set()

        def on_message(client, userdata, message):
            # pylint: disable=unused-argument
            with lock:
                messages.setdefault(message.topic, message.payload)
                has_data = any("/json/data/" in topic for topic in messages)
                has_metadata = any("/json/metadata/" in topic for topic in messages)
                if has_data and has_metadata:
                    completed.set()

        client.on_connect = on_connect
        client.on_subscribe = on_subscribe
        client.on_message = on_message

        try:
            client.connect("localhost", 1883, 60)
            client.loop_start()

            self.assertTrue(connected.wait(10), "V3 MQTT connection timeout")
            self.assertFalse(errors, str(errors))

            self.assertTrue(subscribed.wait(10), "V3 subscription timeout")
            self.assertFalse(errors, str(errors))

            finished = completed.wait(45)

            with lock:
                received = dict(messages)

            self.assertTrue(
                finished,
                f"V3 PubSub timeout; observed topics: "
                f"{sorted(messages)}; errors: {errors}",
            )

            data = [
                (topic, payload)
                for topic, payload in received.items()
                if "/json/data/" in topic
            ]
            metadata = [
                (topic, payload)
                for topic, payload in received.items()
                if "/json/metadata/" in topic
            ]

            for topic, payload in (data[0], metadata[0]):
                with self.subTest(topic=topic):
                    decoded = json.loads(payload.decode("utf-8"))
                    self.assertIsInstance(decoded, dict)
                    self.assertTrue(decoded)
        finally:
            client.disconnect()
            client.loop_stop()

    def receive_message(self, topic: str, timeout: int = 10) -> Any:
        """
        This helper function subscribes to a topic and waits for a message or until the timeout.
        It then returns the received message as bytes.

        Parameters:
        - topic: the MQTT topic to subscribe to.
        - timeout: the amount of time in seconds to wait for a message. Default is 10 seconds.

        Returns:
        - The payload of the received MQTT message as bytes.
        """
        received_msg = None

        def on_message(client, userdata, msg):
            # pylint: disable=unused-argument
            nonlocal received_msg
            if msg.topic == topic:
                received_msg = msg.payload

        self.client.on_message = on_message
        self.client.subscribe(topic)
        timeout_time = time.time() + timeout
        while received_msg is None and time.time() < timeout_time:
            self.client.loop()
        return received_msg

    def receive_message_as_json(self, topic: str, timeout: int = 10) -> dict:
        """
        This helper function uses receive_message() to get a message,
        then it decodes and deserializes it from JSON to a Python dictionary and returns it.

        Parameters:
        - topic: the MQTT topic to subscribe to.
        - timeout: the amount of time in seconds to wait for a message. Default is 10 seconds.

        Returns:
        - The payload of the received MQTT message as a Python dictionary.
        """
        received_msg: Optional[bytes] = self.receive_message(topic, timeout)
        if received_msg is not None:
            return json.loads(received_msg.decode("utf-8"))
        return {}


if __name__ == "__main__":
    unittest.main()
