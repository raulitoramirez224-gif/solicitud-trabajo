package com.gastos.app;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.widget.RemoteViews;

public class AhorroWidget extends AppWidgetProvider {
    static final double META = 12.0;
    // PendingIntent.FLAG_IMMUTABLE (API 23+), required on Android 12 and later.
    static final int FLAG_IMMUTABLE = 0x04000000;

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        for (int id : ids) mgr.updateAppWidget(id, build(ctx));
    }

    static void refresh(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, AhorroWidget.class));
        for (int id : ids) mgr.updateAppWidget(id, build(ctx));
    }

    static RemoteViews build(Context ctx) {
        SharedPreferences p = ctx.getSharedPreferences("gastos", Context.MODE_PRIVATE);
        RemoteViews v = new RemoteViews(ctx.getPackageName(), R.layout.widget);
        if (p.contains("left")) {
            double left = p.getFloat("left", 0f);
            String txt;
            if (left >= META) txt = String.format("Te sobran $%.2f. No los gastes: ya tienes tus $12", left);
            else if (left > 0) txt = String.format("Solo te sobran $%.2f. Te faltan $%.2f", left, META - left);
            else txt = "Te pasaste del presupuesto. Aguanta, gordito";
            v.setTextViewText(R.id.sub, txt);
        }
        Intent open = new Intent(ctx, MainActivity.class);
        PendingIntent pi = PendingIntent.getActivity(ctx, 0, open,
                PendingIntent.FLAG_UPDATE_CURRENT | FLAG_IMMUTABLE);
        v.setOnClickPendingIntent(R.id.root, pi);
        return v;
    }
}
