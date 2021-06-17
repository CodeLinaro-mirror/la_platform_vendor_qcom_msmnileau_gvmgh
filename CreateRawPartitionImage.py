#Copyright (c) 2021 The Linux Foundation. All rights reserved.

#Redistribution and use in source and binary forms, with or without
#modification, are permitted provided that the following conditions are
#met:
#    * Redistributions of source code must retain the above copyright
#      notice, this list of conditions and the following disclaimer.
#    * Redistributions in binary form must reproduce the above
#      copyright notice, this list of conditions and the following
#      disclaimer in the documentation and/or other materials provided
#      with the distribution.
#    * Neither the name of The Linux Foundation nor the names of its
#      contributors may be used to endorse or promote products derived
#      from this software without specific prior written permission.

#THIS SOFTWARE IS PROVIDED "AS IS" AND ANY EXPRESS OR IMPLIED
#WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
#MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT
#ARE DISCLAIMED.  IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS
#BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
#CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
#SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR
#BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
#WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE
#OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN
#IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.


#
# Create a partition image suitable for programming onto the target
# Parsed by RawPartitionReadHeader in emmc-guest_image_loader_as0.c
#
import argparse
import os
import sys
import tempfile

if sys.version_info < (3,0):
    print('This script requires Python 3 or greater')
    sys.exit(1)

def CreatePartitionImage(outfp, infp, infpzipped, sigfp):
    '''Create a partition image in outName containing inName
    and sigName files.'''

    inStat = os.fstat(infp.fileno())
    sigStat = os.fstat(sigfp.fileno())
    # Both input and signature files should start at a multiple of
    # fileAlignment. Must be a power of two and a multiple of the
    # sector size of the storage media
    fileAlignment = 4096

    # Write out the header bytes
    # Magic number
    outfp.write(b'\x69\x92\x31\x7b')
    # Version of header format
    #  Version 1: 512 byte sectors assumed
    #  Version 2: Up to 4096 byte sectors supported
    outfp.write((2).to_bytes(4, byteorder='little'))
    # Is the input file gzipped?
    outfp.write(infpzipped.to_bytes(4, byteorder='little'))
    # Offset of the input file
    outfp.write(fileAlignment.to_bytes(4, byteorder='little'))
    # Length of the input file
    outfp.write(inStat.st_size.to_bytes(4, byteorder='little'))
    # Offset of the signature file is the header size,
    # plus the input file size, rounded up to the nearest
    # multiple of fileAlignment
    sigOff = fileAlignment + inStat.st_size
    sigOff += (fileAlignment - 1)
    sigOff &= ~(fileAlignment - 1)
    outfp.write(sigOff.to_bytes(4, byteorder='little'))
    # Length of the signature file
    outfp.write(sigStat.st_size.to_bytes(4, byteorder='little'))

    # Write out the input file
    outfp.seek(fileAlignment)
    inDat = infp.read()
    outfp.write(inDat)
    infp.close()

    # Write out the signature file
    outfp.seek(sigOff)
    sigDat = sigfp.read()
    outfp.write(sigDat)

    # Make sure the image has at least fileAlignment bytes after
    # sigOff.
    fEnd = sigOff + sigStat.st_size
    fEnd += (fileAlignment - 1)
    fEnd &= ~(fileAlignment - 1)
    outfp.seek(fEnd)
    outfp.truncate()
    sigfp.close()

    outfp.close()


if __name__ == "__main__":
    argparser = argparse.ArgumentParser(description='Bundle a file and a signature into a partition image suitable for loading with storage-guest_image_loader. Store the image to the board using fastboot.')

    argparser.add_argument('output', help='Output filename',
                           type=argparse.FileType('w+b'))
    argparser.add_argument('input',  help='Input filename',
                           type=argparse.FileType('rb'))
    argparser.add_argument('signature', help='Signature of INPUT (optional)',
                           type=argparse.FileType('rb'),
                           nargs='?', default=tempfile.TemporaryFile())
    argparser.add_argument('--gz', help='Input file is in gzip format',
                           action='store_true')

    args = argparser.parse_args()

    CreatePartitionImage(args.output, args.input, args.gz, args.signature)
