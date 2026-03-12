#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <cextdecs.h>  // NonStop server system procedure use
#include <tal.h>

// $RECEIVE file number is kept
static short receive_fnum = -1;

// System message type is defined
#define SYSTEM_MSG_OPEN  -103
#define SYSTEM_MSG_CLOSE -104

// Open $RECEIVE
short open_receive() {
    short error;
    error = FILE_OPEN_("$RECEIVE", 
                        8,
                        &receive_fnum,
                        ,
                        ,
                        ,
                        10,
                        ,
                        ,
                        ,
                        ,
                        );  // $RECEIVE, file number, only RECEIVE-DEPTH=10 specified
    return error;
}

// Read message from $RECEIVE
char* read_receive(char* buffer, short* read_count, short max_read, short* error) {
    short last_error;
    int result_int;
    int getinfo_error_int;
    short result;
    short getinfo_error;
    char* open_msg = NULL;
    char* close_msg = NULL;
    char* other_msg = NULL;
    signed short sysmsg_num;
    if (!buffer) {
        if (error) *error = -1;
        return NULL;
    }
    // Execute READUPDATEX
    result_int = READUPDATEX(receive_fnum, buffer, max_read, (unsigned short*)read_count);
    result = (short)result_int;
    if (!(result == 0 || result == 6)) {
        if (error) *error = result;
        return NULL;
    }
    // Call FILE_GETINFO_ to get error information (only file number and last-error specified)
    getinfo_error_int = FILE_GETINFO_(receive_fnum, &last_error);
    getinfo_error = (short)getinfo_error_int;
    if (getinfo_error != 0) {
        if (error) *error = getinfo_error;
        return NULL;
    }
    // System message processing
    if (last_error == 6) {  // System message
        sysmsg_num = 0;
        sysmsg_num = (signed short)(((unsigned char)buffer[0] << 8) | (unsigned char)buffer[1]);
        if (sysmsg_num == -103) {
            open_msg = (char*)malloc(5);
            strcpy(open_msg, "OPEN");
            *read_count = 4;
            *error = 0;
            return open_msg;
        } else if (sysmsg_num == -104) {
            close_msg = (char*)malloc(6);
            strcpy(close_msg, "CLOSE");
            *read_count = 5;
            *error = 0;
            return close_msg;
        } else {
            REPLYX(NULL, 0);
            *error = 0;
            other_msg = (char*)malloc(6);
            strcpy(other_msg, "OTHER");
            *read_count = 5;
            return other_msg;
        }
    }
    // Normal message or other system message
    *error = 0;
    return buffer;
}

// Reply to $RECEIVE
short reply_receive(const char *buffer, short write_count) {
    int error_int;
    short error;
    error_int = REPLYX(buffer, write_count);  // Only message buffer and message length specified
    error = (short)error_int;
    return error;
}

// Close $RECEIVE
short close_receive() {
    short error;
    if (receive_fnum != -1) {
        error = FILE_CLOSE_(receive_fnum);
        receive_fnum = -1;
        return error;
    }
    return 0;
} 
