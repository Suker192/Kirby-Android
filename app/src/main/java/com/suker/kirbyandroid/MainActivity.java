package com.suker.kirbyandroid;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Color;
import android.view.View;
import android.view.MotionEvent;

public class MainActivity extends Activity {

    static {
        System.loadLibrary("kirby");
    }

    public native String nativeGetStatus();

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
        setContentView(new KirbyView());
    }

    class KirbyView extends View {
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        String touchMessage = "Toque na tela para testar";

        KirbyView() {
            super(MainActivity.this);
            setFocusable(true);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);

            canvas.drawColor(Color.rgb(23, 19, 33));

            paint.setColor(Color.rgb(245, 138, 181));
            canvas.drawCircle(getWidth() / 2f, getHeight() / 2f - 35, 55, paint);

            paint.setColor(Color.WHITE);
            paint.setTextAlign(Paint.Align.CENTER);
            paint.setTextSize(30);
            canvas.drawText("KIRBY ANDROID", getWidth() / 2f,
                getHeight() / 2f + 65, paint);

            paint.setTextSize(17);
            canvas.drawText(nativeGetStatus(), getWidth() / 2f,
                getHeight() / 2f + 100, paint);

            paint.setTextSize(15);
            canvas.drawText(touchMessage, getWidth() / 2f,
                getHeight() - 35, paint);
        }

        @Override
        public boolean onTouchEvent(MotionEvent event) {
            if (event.getAction() == MotionEvent.ACTION_DOWN) {
                touchMessage = "Toque detectado!";
                invalidate();
                return true;
            }
            return true;
        }
    }
}
