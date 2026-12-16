set -e
P=$HOME/origin-build
mkdir -p $P/src $P/mac $P/android/sdk/ndk
command -v ninja >/dev/null && command -v cmake >/dev/null || { sudo apt-get update; sudo apt-get install -y ninja-build cmake; }
cd $P/src
curl -fLO https://github.com/Mbed-TLS/mbedtls/releases/download/mbedtls-3.6.2/mbedtls-3.6.2.tar.bz2
curl -fLO https://curl.se/download/curl-8.11.1.tar.xz
curl -fL https://github.com/libsdl-org/SDL/releases/download/release-2.30.12/SDL2-2.30.12.tar.gz | tar -xz -C $P/mac
N=$P/android/sdk/ndk/27.2.12479018
if [ ! -d $N ]; then
  curl -fLO https://dl.google.com/android/repository/android-ndk-r27c-linux.zip
  unzip -q android-ndk-r27c-linux.zip && mv android-ndk-r27c $N && rm android-ndk-r27c-linux.zip
fi
