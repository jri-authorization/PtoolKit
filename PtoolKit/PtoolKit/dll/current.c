#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <cextdecs.h>
#include <tal.h>
#include <unistd.h>

// Global file number for TFILE
static short tfile_filenum = -1;
int current_tag = 0;

// Initialize function to explicitly open TFILE
void current_init() {
    static const char tmpname[] = "$TMP";
    if (tfile_filenum >= 0) {
        return;
    }
    FILE_OPEN_(tmpname, 4, &tfile_filenum); // 4 bytes
}


// Begin transaction
void current_begin() {
    current_init(); /* Always open TFILE */
    (void)BEGINTRANSACTION(&current_tag);
}

// Commit transaction
void current_commit() {
    (void)RESUMETRANSACTION(current_tag);
    (void)ENDTRANSACTION();
    current_tag = 0; /* Initialize tag after transaction ends */
}

// Rollback transaction
void current_rollback() {
    (void)RESUMETRANSACTION(current_tag);
    (void)ABORTTRANSACTION();
    current_tag = 0; /* Initialize tag after transaction abort */
} 
