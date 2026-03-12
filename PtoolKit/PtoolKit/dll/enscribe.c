#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <cextdecs.h>

// NonStop server specific header file
#include <tal.h>

// External current_tag reference
extern int current_tag;

// Open file
void enscribe_open(const char* filename, short filename_len, short* filenum) {
    // Open file
    FILE_OPEN_((char*)filename, filename_len, filenum);
}

// Set key position
void enscribe_setkey(short filenum, const char* key, short key_length) {
    if (filenum < 0) {
        return;
    }
    // Set key position
    FILE_SETKEY_(filenum, (char*)key, key_length);
}

// Read record
char* enscribe_read(short filenum, short* max_length) {
    char* buffer;
    short original_length;
    unsigned short read_count;
    unsigned short count_read;
    if (filenum < 0) {
        return NULL;
    }
    
    // Store original length
    original_length = *max_length;
    
    // Allocate buffer
    buffer = (char*)malloc(original_length);
    if (!buffer) {
        return NULL;
    }
    
    // Set read count
    read_count = (unsigned short)original_length;
    
    // Read record - count_read will contain actual bytes read
    READX(filenum, buffer, read_count, &count_read);
    
    // Update max_length with actual record length
    *max_length = (short)count_read;
    
    return buffer;
}

// Read record with lock
char* enscribe_readlock(short filenum, short* max_length) {
    char* buffer;
    short original_length;
    unsigned short read_count;
    unsigned short count_read;
    if (filenum < 0) {
        return NULL;
    }
    
    // Store original length
    original_length = *max_length;
    
    // Allocate buffer
    buffer = (char*)malloc(original_length);
    if (!buffer) {
        return NULL;
    }
    
    // Set read count
    read_count = (unsigned short)original_length;
    
    // Read record with lock - count_read will contain actual bytes read
    READUPDATELOCKX(filenum, buffer, read_count, &count_read);
    
    // Update max_length with actual record length
    *max_length = (short)count_read;
    
    return buffer;
}

// Write record
void enscribe_write(short filenum, const char* data, short data_length) {
    if (filenum < 0) {
        return;
    }
    // If transaction is started, resume transaction before writing
    if (current_tag != 0) {
        int error = RESUMETRANSACTION(current_tag);
        if (error != 0) {
            printf("[ERROR] RESUMETRANSACTION in enscribe_write failed. error=%d\n", error);
        }
    }
    // Write record
    WRITEX(filenum, (char*)data, data_length);
}

// Update record and unlock
void enscribe_writeupdateunlock(short filenum, const char* data, short data_length) {
    if (filenum < 0) {
        return;
    }
    // If transaction is started, resume transaction before writing
    if (current_tag != 0) {
        int error = RESUMETRANSACTION(current_tag);
        if (error != 0) {
            printf("[ERROR] RESUMETRANSACTION in enscribe_writeupdateunlock failed. error=%d\n", error);
        }
    }
    // Update record and unlock
    WRITEUPDATEUNLOCKX(filenum, (char*)data, data_length);
}

// Get last IO operation error code
short enscribe_getinfo(short filenum) {
    short last_error;
    if (filenum < 0) {
        return -1;
    }
    FILE_GETINFO_(filenum, &last_error);
    return last_error;
}

// Close file
void enscribe_close(short filenum) {
    if (filenum < 0) {
        return;
    }
    // Close file
    FILE_CLOSE_(filenum);
}

// Memory free function
void enscribe_free_buffer(char* buffer) {
    if (buffer) {
        free(buffer);
    }
} 
