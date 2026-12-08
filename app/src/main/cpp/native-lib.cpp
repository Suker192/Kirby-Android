#include <jni.h>

extern "C"
JNIEXPORT jstring JNICALL
Java_com_suker_kirbyandroid_MainActivity_nativeGetStatus(
    JNIEnv* env,
    jobject /* this */) {

    return env->NewStringUTF(
        "C++ NDK ativo | Android nativo"
    );
}
