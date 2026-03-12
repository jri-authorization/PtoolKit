#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <cextdecs.h>

// NonStop server specific header file
#include <tal.h>

// Open process
void process_open(const char* process_name, short* filenum) {
    // Open process
    FILE_OPEN_(process_name, (short)strlen(process_name), filenum);
}

// Send message using WRITEX
void process_write(short filenum, const char* message, short message_length) {
    extern int current_tag;
    if (filenum < 0) {
        return;
    }
    
    // If transaction is started, resume transaction before writing
    if (current_tag != 0) {
        int error = RESUMETRANSACTION(current_tag);
        if (error != 0) {
            printf("[ERROR] RESUMETRANSACTION in process_write failed. error=%d\n", error);
        }
    }
    
    // Send message using WRITEX
    // WRITEX: filenum, buffer, write-count, [count-written], [tag]
    WRITEX(filenum, message, message_length);
}

// Send message and receive response
// WRITEREADX stores the response message in the buffer for the sent message
char* process_writeread(short filenum, const char* message, short message_length, short max_response_length, unsigned short* actual_response_length) {
    char* buffer;
    unsigned short write_count;
    unsigned short read_count;
    extern int current_tag;
    if (filenum < 0) {
        return NULL;
    }
    
    // Allocate buffer for send message (response is also stored in the same buffer)
    buffer = (char*)malloc(max_response_length);
    if (!buffer) {
        return NULL;
    }
    
    // Copy send message to buffer
    memcpy(buffer, message, message_length);
    
    // Convert to unsigned short as per WRITEREADX specification
    write_count = (unsigned short)message_length;
    read_count = (unsigned short)max_response_length;
    
    // If transaction is started, resume transaction before writing
    if (current_tag != 0) {
        int error = RESUMETRANSACTION(current_tag);
        if (error != 0) {
            printf("[ERROR] RESUMETRANSACTION in process_writeread failed. error=%d\n", error);
        }
    }
    
    // Send message and receive response
    // WRITEREADX: filenum, buffer, write-count, read-count, [count-read], [tag]
    // According to manual: write-count and read-count are unsigned short, count-read is unsigned short _far *
    WRITEREADX(filenum, buffer, write_count, read_count, actual_response_length);
    
    // Return buffer containing response message
    return buffer;
}

// Memory free function
void process_free_buffer(char* buffer) {
    if (buffer) {
        free(buffer);
    }
}

// Close process
void process_close(short filenum) {
    if (filenum >= 0) {
        FILE_CLOSE_(filenum);
    }
} 
