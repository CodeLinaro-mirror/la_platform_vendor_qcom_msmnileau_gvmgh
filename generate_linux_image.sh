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

#!/bin/bash

###############################################################################
#                                                                             #
# Usage: generate_linux_image.sh <Linux Kernel Image>                         #
#                                                                             #
# To run this script copy the following file to the same folder as the script #
#    ghs_apps_proc/linux_images/empty.sig                                     #
#    ghs_apps_proc/linux_images/private.pem                                   #
#    ghs_apps_proc/linux_images/public.pem                                    #
#    ghs_apps_proc/qc_bsp/build-root/CreateRawPartitionImage.py               #
###############################################################################

function CHECK_RETURN {
    "$@"
    local status=$?
    if [ $status -ne 0 ]; then
          echo "error with $1" >&2
          exit $status
    fi
}

if command -v python3 &>/dev/null; then
	PYTHON_CMD=python3
else
	echo "***** Python 3 is not installed!!! *****"
	echo
	echo "Atempting to run with python 2.7, may fail"
	PYTHON_CMD=python
fi

if [[ "$OPENSSL_LINUX_VERIFY" -eq "1" ]]; then
	CHECK_RETURN openssl dgst -sha256 -sign private.pem -out linux_kernel.sig $1
	CHECK_RETURN $PYTHON_CMD device/qcom/msmnile_gvmgh/CreateRawPartitionImage.py out/target/product/msmnile_gvmgh/linux_kernel.img $1 device/qcom/msmnile_gvmgh/linux_kernel.sig
else
	CHECK_RETURN $PYTHON_CMD device/qcom/msmnile_gvmgh/CreateRawPartitionImage.py out/target/product/msmnile_gvmgh/linux_kernel.img $1 device/qcom/msmnile_gvmgh/empty.sig
fi

