import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650

DELTA = {  # 押下キーと移動量の対応辞書（キー：押下キー，値：移動量タプル）
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}


os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect または 爆弾Rect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:  # 横方向判定
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:  # 縦方向判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する
    画面を半透明の黒でブラックアウトし，
    泣いているこうかとん画像と「Game Over」の文字列を表示する
    引数 screen：画面Surface
    戻り値：なし
    """
    # 1. 黒い矩形を描画するための空のSurfaceを作り，黒い矩形を描画する
    bo_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(bo_img, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    # 2. 1のSurfaceの透明度を設定する（0：完全に透明 ～ 255：不透明）
    bo_img.set_alpha(200)
    # 3. 白文字で「Game Over」と書かれたフォントSurfaceを作り，1にblitする
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = WIDTH // 2, HEIGHT // 2  # 画面の中央に配置する
    bo_img.blit(txt, txt_rct)
    # 4. 泣いているこうかとん画像のSurfaceを作り，文字の左右にblitする
    kk_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = txt_rct.left - 50, HEIGHT // 2  # 文字の左側
    bo_img.blit(kk_img, kk_rct)
    kk_rct.center = txt_rct.right + 50, HEIGHT // 2  # 文字の右側
    bo_img.blit(kk_img, kk_rct)
    # 5. 1のSurfaceを画面Surfaceにblitする
    screen.blit(bo_img, [0, 0])
    # 6. 画面を更新して，5秒間止める
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    時間とともに爆弾を拡大，加速させるためのリストを準備する
    戻り値：タプル（大きさを10段階に変えた爆弾Surfaceのリスト，
                    10段階の加速度のリスト）
    """
    bb_accs = [a for a in range(1, 11)]  # 加速度のリスト（1倍～10倍）
    bb_imgs = []  # 爆弾Surfaceのリスト（半径10～100）
    for r in range(1, 11):  # r：爆弾の大きさの段階（1～10）
        bb_img = pg.Surface((20 * r, 20 * r))  # 一辺が20*rの空のSurfaceを作る
        # Surfaceの中心(10*r, 10*r)に，半径10*rの赤い円を描く
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))  # 四隅の黒い部分を透明にする
        bb_imgs.append(bb_img)  # 作った爆弾Surfaceをリストに追加する
    return bb_imgs, bb_accs  # 爆弾Surfaceのリストと加速度のリストを返す


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    飛ぶ方向に従ってこうかとん画像を切り替えるための辞書を作る
    戻り値：辞書（キー：押下キーに対する移動量の合計値タプル，
                  値：その方向を向いたこうかとん画像Surface）
    """
    kk_img_l = pg.image.load("fig/3.png")  # 左向きのこうかとん（元画像）
    kk_img_r = pg.transform.flip(kk_img_l, True, False)  # 右向きのこうかとん
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img_l, 0, 0.9),  # キー押下がない場合
        (+5, 0): pg.transform.rotozoom(kk_img_r, 0, 0.9),  # 右
        (+5, -5): pg.transform.rotozoom(kk_img_r, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(kk_img_r, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(kk_img_l, -45, 0.9),  # 左上
        (-5, 0): pg.transform.rotozoom(kk_img_l, 0, 0.9),  # 左
        (-5, +5): pg.transform.rotozoom(kk_img_l, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(kk_img_r, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(kk_img_r, -45, 0.9),  # 右下
    }
    return kk_dict


def calc_orientation(org: pg.Rect, dst: pg.Rect,
                     current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    orgから見て，dstがある方向（＝移動すべき方向）のベクトルを計算する
    引数1 org：爆弾Rect
    引数2 dst：こうかとんRect
    引数3 current_xy：計算前の方向ベクトル（今の爆弾の速度）
    戻り値：ノルムが√50になるように正規化した方向ベクトル（vx, vy）
            ただし，orgとdstの距離が300未満なら，慣性としてcurrent_xyを返す
    """
    x_diff = dst.centerx - org.centerx  # 差ベクトルのx成分
    y_diff = dst.centery - org.centery  # 差ベクトルのy成分
    norm = math.sqrt(x_diff ** 2 + y_diff ** 2)  # 差ベクトルのノルム（＝距離）
    if norm < 300:  # 近すぎるときは追従せず，今の方向にそのまま進む
        return current_xy
    vx = x_diff / norm * math.sqrt(50)  # ノルムが√50になるように正規化する
    vy = y_diff / norm * math.sqrt(50)
    return vx, vy


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    kk_imgs = get_kk_imgs()  # 飛ぶ方向ごとのこうかとん画像の辞書
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_imgs, bb_accs = init_bb_imgs()  # 拡大爆弾のリスト，加速度のリスト
    bb_img = bb_imgs[0]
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
        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾が重なっていたら
            gameover(screen)  # ゲームオーバー画面を5秒間表示する
            return
        screen.blit(bg_img, [0, 0])
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))  # こうかとんへ向かう
        stage = min(tmr // 500, 9)  # 500フレーム（10秒）ごとに1段階上げる
        avx = vx * bb_accs[stage]  # 加速後の横方向速度
        avy = vy * bb_accs[stage]  # 加速後の縦方向速度
        bb_img = bb_imgs[stage]  # 拡大後の爆弾Surface
        bb_rct.width = bb_img.get_rect().width  # 爆弾Rectの大きさも合わせる
        bb_rct.height = bb_img.get_rect().height
        bb_rct.clamp_ip(screen.get_rect())  # 拡大ではみ出した分は画面内に戻す
        bb_rct.move_ip(avx, avy)  # 爆弾を速度に応じて移動させる
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横方向にはみ出したら
            vx *= -1  # 横方向速度の符号を反転する
        if not tate:  # 縦方向にはみ出したら
            vy *= -1  # 縦方向速度の符号を反転する
        screen.blit(bb_img, bb_rct)
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, tpl in DELTA.items():
            if key_lst[key]:  # そのキーが押されていたら
                sum_mv[0] += tpl[0]  # 横方向の移動量を加算
                sum_mv[1] += tpl[1]  # 縦方向の移動量を加算
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 画面外に出てしまったら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 更新前の位置に戻す
        kk_img = kk_imgs[tuple(sum_mv)]  # 飛ぶ方向に応じた画像に切り替える
        screen.blit(kk_img, kk_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
