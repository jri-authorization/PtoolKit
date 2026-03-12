import sys
import os
from unittest.mock import MagicMock, patch

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
import receive


class TestRECEIVE:
    """Test for RECEIVE class"""

    @pytest.fixture
    def mock_lib(self):
        """Mock DLL"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_lib = MagicMock()
            mock_cdll.return_value = mock_lib
            mock_lib.open_receive.return_value = 0
            mock_lib.read_receive.return_value = None
            mock_lib.reply_receive.return_value = 0
            mock_lib.close_receive.return_value = 0
            yield mock_lib

    def test_init_success(self, mock_lib):
        """Verify initialization succeeds"""
        rcv = receive.RECEIVE()
        mock_lib.open_receive.assert_not_called()  # Not opened during initialization

    def test_open_success(self, mock_lib):
        """Verify open succeeds"""
        rcv = receive.RECEIVE()
        rcv.open()
        mock_lib.open_receive.assert_called_once()

    def test_open_failure(self, mock_lib):
        """Verify exception is raised when open fails"""
        mock_lib.open_receive.return_value = 1
        rcv = receive.RECEIVE()
        with pytest.raises(RuntimeError):
            rcv.open()

    def test_reply_success(self, mock_lib):
        """Verify reply succeeds"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        test_data = b"test response"
        rcv.reply(test_data)
        mock_lib.reply_receive.assert_called_once()

    def test_reply_failure(self, mock_lib):
        """Verify exception is raised when reply fails"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        mock_lib.reply_receive.return_value = 1
        with pytest.raises(RuntimeError):
            rcv.reply(b"test")

    def test_close_success(self, mock_lib):
        """Verify close succeeds"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        rcv.close()
        mock_lib.close_receive.assert_called_once()
        assert rcv.open_count == 0

    def test_close_failure(self, mock_lib):
        """Verify exception is raised when close fails"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        mock_lib.close_receive.return_value = 1
        with pytest.raises(RuntimeError):
            rcv.close()

    def test_string_reply(self, mock_lib):
        """Verify string reply works"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        test_str = "test string"
        rcv.reply(test_str)
        mock_lib.reply_receive.assert_called_once()

    def test_read_success(self, mock_lib):
        """Verify read succeeds"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        test_data = b"test message"

        def side_effect(buffer, read_count, max_length, error):
            # Copy test data to buffer
            for i, b in enumerate(test_data):
                buffer[i] = b
            # Set read size
            read_count._obj.value = len(test_data)
            # No error
            error._obj.value = 0
            # Return buffer
            return buffer

        mock_lib.read_receive.side_effect = side_effect

        data = rcv.read()
        assert data == test_data
        mock_lib.read_receive.assert_called_once()

    def test_read_failure(self, mock_lib):
        """Verify None is returned when read fails"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open

        def side_effect(buffer, read_count, max_length, error):
            error._obj.value = 1
            return None

        mock_lib.read_receive.side_effect = side_effect

        data = rcv.read()
        assert data is None

    def test_read_system_message_open(self, mock_lib):
        """Verify open system message processing"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open

        call_count = 0

        # Open message (returns "OPEN" string)
        def open_message_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1

            if call_count == 1:
                # First time: Open message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4  # Length of "OPEN"
                error._obj.value = 0
                return buffer
            else:
                # Second time and after: Return error to end loop
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = open_message_effect
        data = rcv.read()
        assert data is None  # None because only system message
        assert rcv.open_count == 1  # Open count increased
        assert call_count == 2  # Called 2 times (OPEN + error)

    def test_read_system_message_close(self, mock_lib):
        """Verify close system message processing"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        rcv._open_count = 1  # Set open count to 1

        call_count = 0

        # Close message (returns "CLOSE" string)
        def close_message_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1

            if call_count == 1:
                # First time: Close message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5  # Length of "CLOSE"
                error._obj.value = 0
                return buffer
            else:
                # Second time and after: Return error to end loop
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = close_message_effect
        data = rcv.read()
        assert data is None  # None because only system message
        assert rcv.open_count == 0  # Open count decreased
        assert call_count == 1  # Called 1 time (CLOSE makes open count 0 and ends)

    def test_read_system_message_close_final(self, mock_lib):
        """Verify final close message processing"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open
        rcv._open_count = 1  # Set open count to 1

        call_count = 0

        # Close message (returns "CLOSE" string)
        def close_message_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1

            if call_count == 1:
                # First time: Close message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5  # Length of "CLOSE"
                error._obj.value = 0
                return buffer
            else:
                # Second time and after: Return error to end loop
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = close_message_effect
        data = rcv.read()
        assert data is None  # None because open count became 0
        assert rcv.open_count == 0  # Open count became 0
        assert call_count == 1  # Called 1 time (CLOSE makes open count 0 and ends)

    def test_read_system_message_then_normal_message(self, mock_lib):
        """Verify processing when normal message comes after system message"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open

        call_count = 0

        def mixed_message_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1

            if call_count == 1:
                # First time: Open message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Normal message
                normal_str = b"Hello, World!"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Third time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = mixed_message_effect
        data = rcv.read()

        assert data == b"Hello, World!"  # Normal message is returned
        assert rcv.open_count == 1  # Open count increased
        assert call_count == 2  # Called 2 times (OPEN + normal message)

    def test_read_multiple_system_messages(self, mock_lib):
        """Verify processing when multiple system messages come consecutively"""
        rcv = receive.RECEIVE()
        rcv.open()  # Explicitly open

        call_count = 0

        def multiple_system_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1

            if call_count == 1:
                # First time: Open message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Close message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Normal message
                normal_str = b"Test Message"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fourth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = multiple_system_effect
        data = rcv.read()

        assert data is None  # None returned because OPEN→CLOSE makes open_count==0
        assert rcv.open_count == 0  # Open count is 0 (OPEN + CLOSE)
        assert call_count == 2  # Called 2 times (OPEN + CLOSE)

    def test_read_invalid_max_length_type(self, mock_lib):
        """Test read with invalid max_length type"""
        rcv = receive.RECEIVE()
        rcv.open()
        with pytest.raises(TypeError):
            rcv.read("invalid")

    def test_read_invalid_max_length_value(self, mock_lib):
        """Test read with invalid max_length value"""
        rcv = receive.RECEIVE()
        rcv.open()
        with pytest.raises(ValueError):
            rcv.read(0)

    def test_read_open_count_zero_return_none(self, mock_lib):
        """Test read when open count becomes 0"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        call_count = 0
        def open_close_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                # First time: Return "OPEN"
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4  # Length of "OPEN"
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Return "CLOSE"
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5  # Length of "CLOSE"
                error._obj.value = 0
                return buffer
            else:
                # Third time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = open_close_effect
        data = rcv.read()
        
        assert data is None  # None because open count became 0
        assert rcv.open_count == 0  # Open count is 0
        assert call_count == 2  # Called 2 times (OPEN + CLOSE)

    def test_reply_with_string_data(self, mock_lib):
        """Test reply with string data"""
        rcv = receive.RECEIVE()
        rcv.open()
        rcv.reply("Hello")
        mock_lib.reply_receive.assert_called_once()

    def test_reply_with_invalid_data_type(self, mock_lib):
        """Test reply with invalid data type"""
        rcv = receive.RECEIVE()
        rcv.open()
        with pytest.raises(TypeError):
            rcv.reply(123)  # Invalid type

    def test_read_result_none(self, mock_lib):
        """Test read when result is None (line 117)"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        # Mock to return None result
        mock_lib.read_receive.return_value = None
        
        data = rcv.read()
        assert data is None

    def test_read_other_message_retry(self, mock_lib):
        """Test read when OTHER message is received (line 135)"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        call_count = 0
        def other_message_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: Return "OTHER"
                other_str = b"OTHER"
                for i, b in enumerate(other_str):
                    buffer[i] = b
                read_count._obj.value = 5  # Length of "OTHER"
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Return normal message
                normal_str = b"Hello, World!"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Third time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = other_message_effect
        data = rcv.read()
        
        assert data == b"Hello, World!"  # Should get normal message after OTHER
        assert call_count == 2  # Called 2 times (OTHER + normal message)

    def test_read_continue_after_open_then_open(self, mock_lib):
        """Test continue after OPEN message, then another OPEN message"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        call_count = 0
        def open_open_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: First OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Second OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Normal message
                normal_str = b"Test Message"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fourth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = open_open_effect
        data = rcv.read()
        
        assert data == b"Test Message"  # Should get normal message after both OPENs
        assert rcv.open_count == 2  # Open count should be 2 (both OPENs)
        assert call_count == 3  # Called 3 times (OPEN + OPEN + normal message)

    def test_read_continue_after_close_then_close(self, mock_lib):
        """Test continue after CLOSE message, then another CLOSE message"""
        rcv = receive.RECEIVE()
        rcv.open()
        rcv._open_count = 2  # Set initial open count to 2
        
        call_count = 0
        def close_close_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: First CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Second CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            else:
                # Third time and after: Error (should not reach here)
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = close_close_effect
        data = rcv.read()
        
        assert data is None  # Should return None because open_count became 0
        assert rcv.open_count == 0  # Open count should be 0 (2 - 2 CLOSEs)
        assert call_count == 2  # Called 2 times (CLOSE + CLOSE, then stops because open_count=0)

    def test_read_continue_multiple_opens_then_normal(self, mock_lib):
        """Test continue with multiple consecutive OPEN messages, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        call_count = 0
        def multiple_opens_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: First OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Second OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Third OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 4:
                # Fourth time: Normal message
                normal_str = b"Final Message"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fifth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = multiple_opens_effect
        data = rcv.read()
        
        assert data == b"Final Message"  # Should get normal message after all OPENs
        assert rcv.open_count == 3  # Open count should be 3 (all three OPENs)
        assert call_count == 4  # Called 4 times (OPEN + OPEN + OPEN + normal message)

    def test_read_continue_open_close_open_then_normal(self, mock_lib):
        """Test continue with OPEN->CLOSE->OPEN sequence, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        rcv._open_count = 1  # Set initial open count to 1 to avoid early termination
        
        call_count = 0
        def open_close_open_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Another OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 4:
                # Fourth time: Normal message
                normal_str = b"Test After Sequence"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fifth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = open_close_open_effect
        data = rcv.read()
        
        assert data == b"Test After Sequence"  # Should get normal message after sequence
        assert rcv.open_count == 2  # Open count should be 2 (1 + OPEN - CLOSE + OPEN = 2)
        assert call_count == 4  # Called 4 times (OPEN + CLOSE + OPEN + normal message)

    def test_read_continue_open_then_other_then_normal(self, mock_lib):
        """Test continue after OPEN message, then OTHER message, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        call_count = 0
        def open_other_normal_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: OTHER message
                other_str = b"OTHER"
                for i, b in enumerate(other_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Normal message
                normal_str = b"Final Message"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fourth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = open_other_normal_effect
        data = rcv.read()
        
        assert data == b"Final Message"  # Should get normal message after OPEN + OTHER
        assert rcv.open_count == 1  # Open count should be 1 (OPEN)
        assert call_count == 3  # Called 3 times (OPEN + OTHER + normal message)

    def test_read_continue_close_then_other_then_normal(self, mock_lib):
        """Test continue after CLOSE message, then OTHER message, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        rcv._open_count = 2  # Set initial open count to 2
        
        call_count = 0
        def close_other_normal_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: OTHER message
                other_str = b"OTHER"
                for i, b in enumerate(other_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Normal message
                normal_str = b"Final Message"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fourth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = close_other_normal_effect
        data = rcv.read()
        
        assert data == b"Final Message"  # Should get normal message after CLOSE + OTHER
        assert rcv.open_count == 1  # Open count should be 1 (2 - CLOSE)
        assert call_count == 3  # Called 3 times (CLOSE + OTHER + normal message)

    def test_read_continue_multiple_opens_and_closes_then_normal(self, mock_lib):
        """Test continue with multiple OPEN and CLOSE messages, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        call_count = 0
        def multiple_opens_closes_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 4:
                # Fourth time: OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 5:
                # Fifth time: Normal message
                normal_str = b"Final Complex Message"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Sixth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = multiple_opens_closes_effect
        data = rcv.read()
        
        assert data == b"Final Complex Message"  # Should get normal message after complex sequence
        assert rcv.open_count == 2  # Open count should be 2 (OPEN + OPEN - CLOSE + OPEN = 2)
        assert call_count == 5  # Called 5 times (OPEN + OPEN + CLOSE + OPEN + normal message)

    def test_read_continue_open_open_open_then_normal(self, mock_lib):
        """Test continue with three consecutive OPEN messages, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        
        call_count = 0
        def three_opens_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: First OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Second OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Third OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 4:
                # Fourth time: Normal message
                normal_str = b"Message After Three Opens"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fifth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = three_opens_effect
        data = rcv.read()
        
        assert data == b"Message After Three Opens"  # Should get normal message after three OPENs
        assert rcv.open_count == 3  # Open count should be 3 (all three OPENs)
        assert call_count == 4  # Called 4 times (OPEN + OPEN + OPEN + normal message)

    def test_read_continue_close_close_close_then_normal(self, mock_lib):
        """Test continue with three consecutive CLOSE messages, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        rcv._open_count = 4  # Set initial open count to 4 to avoid early termination
        
        call_count = 0
        def three_closes_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: First CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: Second CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Third CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 4:
                # Fourth time: Normal message
                normal_str = b"Message After Three Closes"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Fifth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = three_closes_effect
        data = rcv.read()
        
        assert data == b"Message After Three Closes"  # Should get normal message after three CLOSEs
        assert rcv.open_count == 1  # Open count should be 1 (4 - 3 CLOSEs)
        assert call_count == 4  # Called 4 times (CLOSE + CLOSE + CLOSE + normal message)

    def test_read_continue_open_close_open_close_then_normal(self, mock_lib):
        """Test continue with OPEN->CLOSE->OPEN->CLOSE sequence, then normal message"""
        rcv = receive.RECEIVE()
        rcv.open()
        rcv._open_count = 1  # Set initial open count to 1
        
        call_count = 0
        def open_close_open_close_effect(buffer, read_count, max_length, error):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First time: OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 2:
                # Second time: CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 3:
                # Third time: Another OPEN message
                open_str = b"OPEN"
                for i, b in enumerate(open_str):
                    buffer[i] = b
                read_count._obj.value = 4
                error._obj.value = 0
                return buffer
            elif call_count == 4:
                # Fourth time: Another CLOSE message
                close_str = b"CLOSE"
                for i, b in enumerate(close_str):
                    buffer[i] = b
                read_count._obj.value = 5
                error._obj.value = 0
                return buffer
            elif call_count == 5:
                # Fifth time: Normal message
                normal_str = b"Message After Complex Sequence"
                for i, b in enumerate(normal_str):
                    buffer[i] = b
                read_count._obj.value = len(normal_str)
                error._obj.value = 0
                return buffer
            else:
                # Sixth time and after: Error
                error._obj.value = 1
                return None

        mock_lib.read_receive.side_effect = open_close_open_close_effect
        data = rcv.read()
        
        assert data == b"Message After Complex Sequence"  # Should get normal message after complex sequence
        assert rcv.open_count == 1  # Open count should be 1 (1 + OPEN - CLOSE + OPEN - CLOSE = 1)
        assert call_count == 5  # Called 5 times (OPEN + CLOSE + OPEN + CLOSE + normal message)