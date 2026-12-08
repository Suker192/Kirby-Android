package com.suker.kirbyandroid;

import android.app.Activity;
import android.media.AudioManager;
import android.media.ToneGenerator;
import android.os.Bundle;
import android.graphics.Color;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.TextView;
import android.opengl.GLSurfaceView;

import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;
import android.opengl.GLES20;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;

public class MainActivity extends Activity {
    static {
        System.loadLibrary("kirby");
    }

    public native String nativeGetStatus();

    private GLSurfaceView glView;
    private TextView touchStatus;
    // KIRBY_PASSO3_AUDIO: efeito sonoro original da interface\n    private ToneGenerator kirbyTone;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);

        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
        );

        // KIRBY_PASSO3_AUDIO: inicializa audio da interface\n        if (kirbyTone == null) kirbyTone = new ToneGenerator(AudioManager.STREAM_MUSIC, 65);
        FrameLayout root = new FrameLayout(this);

        glView = new GLSurfaceView(this);
        glView.setEGLContextClientVersion(2);
        glView.setPreserveEGLContextOnPause(true);
        glView.setRenderer(new KirbyRenderer());
        glView.setRenderMode(GLSurfaceView.RENDERMODE_CONTINUOUSLY);
        root.addView(glView, new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.MATCH_PARENT
        ));

        TextView title = new TextView(this);
        title.setText("KIRBY: NIGHTMARE IN DREAM LAND");
        title.setTextColor(Color.WHITE);
        title.setTextSize(15);
        title.setGravity(Gravity.CENTER);
        title.setShadowLayer(5f, 0f, 2f, Color.BLACK);
        FrameLayout.LayoutParams titleParams = new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.WRAP_CONTENT,
            Gravity.TOP | Gravity.CENTER_HORIZONTAL
        );
        titleParams.topMargin = dp(18);
        root.addView(title, titleParams);

        touchStatus = new TextView(this);
        String nativeStatus;
        try {
            nativeStatus = nativeGetStatus();
        } catch (Throwable error) {
            nativeStatus = "JNI indisponível";
        }
        touchStatus.setText("OpenGL ES 2.0 ativo  •  " + nativeStatus);
        touchStatus.setTextColor(Color.WHITE);
        touchStatus.setTextSize(12);
        touchStatus.setGravity(Gravity.CENTER);
        touchStatus.setShadowLayer(4f, 0f, 1f, Color.BLACK);
        FrameLayout.LayoutParams statusParams = new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.WRAP_CONTENT,
            Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL
        );
        statusParams.bottomMargin = dp(18);
        root.addView(touchStatus, statusParams);

        glView.setOnTouchListener((view, event) -> {
            if (event.getAction() == MotionEvent.ACTION_DOWN) {
                // KIRBY_PASSO3_AUDIO: feedback sonoro curto de toque\n                if (kirbyTone != null) kirbyTone.startTone(ToneGenerator.TONE_PROP_BEEP, 70);
                touchStatus.setText("Toque detectado  •  entrada touchscreen pronta");
                return true;
            }
            return true;
        });

        setContentView(root);
    }

    // KIRBY_PASSO3_AUDIO: libera o recurso de audio\n    @Override\n    protected void onDestroy() {\n        if (kirbyTone != null) {\n            kirbyTone.release();\n            kirbyTone = null;\n        }\n        super.onDestroy();\n    }\n
    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    @Override
    protected void onPause() {
        if (glView != null) glView.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (glView != null) glView.onResume();
    }

    private static final class KirbyRenderer implements GLSurfaceView.Renderer {
        private static final String VERTEX_SHADER =
            "attribute vec2 aPosition;\n" +
            "varying vec2 vUv;\n" +
            "void main() {\n" +
            "  vUv = (aPosition + 1.0) * 0.5;\n" +
            "  gl_Position = vec4(aPosition, 0.0, 1.0);\n" +
            "}\n";

        private static final String FRAGMENT_SHADER =
            "precision mediump float;\n" +
            "varying vec2 vUv;\n" +
            "void main() {\n" +
            "  vec3 topColor = vec3(0.10, 0.07, 0.16);\n" +
            "  vec3 bottomColor = vec3(0.34, 0.10, 0.25);\n" +
            "  vec3 color = mix(bottomColor, topColor, vUv.y);\n" +
            "  float d = distance(vUv, vec2(0.50, 0.52));\n" +
            "  float glow = 1.0 - smoothstep(0.08, 0.72, d);\n" +
            "  color = mix(color, vec3(0.95, 0.34, 0.61), glow * 0.22);\n" +
            "  gl_FragColor = vec4(color, 1.0);\n" +
            "}\n";

        private final float[] vertices = {
            -1f, -1f,
             1f, -1f,
            -1f,  1f,
             1f,  1f
        };
        private FloatBuffer vertexBuffer;
        private int program;
        private int positionHandle;

        @Override
        public void onSurfaceCreated(GL10 gl, EGLConfig config) {
            GLES20.glClearColor(0.10f, 0.07f, 0.16f, 1f);
            int vertex = compileShader(GLES20.GL_VERTEX_SHADER, VERTEX_SHADER);
            int fragment = compileShader(GLES20.GL_FRAGMENT_SHADER, FRAGMENT_SHADER);

            program = GLES20.glCreateProgram();
            GLES20.glAttachShader(program, vertex);
            GLES20.glAttachShader(program, fragment);
            GLES20.glLinkProgram(program);

            int[] linked = new int[1];
            GLES20.glGetProgramiv(program, GLES20.GL_LINK_STATUS, linked, 0);
            if (linked[0] == 0) {
                String log = GLES20.glGetProgramInfoLog(program);
                GLES20.glDeleteProgram(program);
                throw new IllegalStateException("Falha ao vincular shaders: " + log);
            }

            GLES20.glDeleteShader(vertex);
            GLES20.glDeleteShader(fragment);
            positionHandle = GLES20.glGetAttribLocation(program, "aPosition");

            ByteBuffer buffer = ByteBuffer.allocateDirect(vertices.length * 4);
            buffer.order(ByteOrder.nativeOrder());
            vertexBuffer = buffer.asFloatBuffer();
            vertexBuffer.put(vertices);
            vertexBuffer.position(0);
        }

        @Override
        public void onSurfaceChanged(GL10 gl, int width, int height) {
            GLES20.glViewport(0, 0, width, height);
        }

        @Override
        public void onDrawFrame(GL10 gl) {
            GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT);
            GLES20.glUseProgram(program);
            vertexBuffer.position(0);
            GLES20.glEnableVertexAttribArray(positionHandle);
            GLES20.glVertexAttribPointer(
                positionHandle, 2, GLES20.GL_FLOAT, false, 0, vertexBuffer
            );
            GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4);
            GLES20.glDisableVertexAttribArray(positionHandle);
        }

        private int compileShader(int type, String source) {
            int shader = GLES20.glCreateShader(type);
            GLES20.glShaderSource(shader, source);
            GLES20.glCompileShader(shader);

            int[] compiled = new int[1];
            GLES20.glGetShaderiv(shader, GLES20.GL_COMPILE_STATUS, compiled, 0);
            if (compiled[0] == 0) {
                String log = GLES20.glGetShaderInfoLog(shader);
                GLES20.glDeleteShader(shader);
                throw new IllegalStateException("Falha ao compilar shader: " + log);
            }
            return shader;
        }
    }
}
