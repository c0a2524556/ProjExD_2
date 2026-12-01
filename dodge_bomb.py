import os
import random
import sys
import pygame as pg


WIDTH, HEIGHT = 1100, 650

DELTA = { 
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}


os.chdir(os.path.dirname(os.path.abspath(__file__)))


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 一辺が20の空のSurfaceを作る
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 半径10の赤い円を描く
    bb_img.set_colorkey((0, 0, 0))  # 四隅の黒い部分を透明にする
    bb_rct = bb_img.get_rect()  # 爆弾Rectを取得する
    # 爆弾がはじめから画面の外にはみ出さないよう，半径10の分だけ内側で乱数を取る
    bb_rct.centerx = random.randint(10, WIDTH - 10)
    bb_rct.centery = random.randint(10, HEIGHT - 10)
    vx, vy = +5, +5  # 爆弾の横方向速度，縦方向速度
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 
        bb_rct.move_ip(vx, vy)  # 爆弾を速度に応じて移動させる
        screen.blit(bb_img, bb_rct)
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, tpl in DELTA.items():
            if key_lst[key]:  # そのキーが押されていたら
                sum_mv[0] += tpl[0]  # 横方向の移動量を加算
                sum_mv[1] += tpl[1]  # 縦方向の移動量を加算
        kk_rct.move_ip(sum_mv)
        screen.blit(kk_img, kk_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
