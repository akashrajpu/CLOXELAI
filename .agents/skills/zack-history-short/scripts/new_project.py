"""Make a ready-to-build project folder for a new Zack-style history short.
    python new_project.py <folder> [--no-assets]
Copies every script + mocap/ + sfx/ + tex/ into <folder>, makes voice/ renders/ out/ modal_src/,
and downloads the Poly Haven (CC0) props and textures the example sets use into <folder>/assets/ (~90 MB).
"""
import os, sys, shutil, subprocess
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_MODELS = ("GothicBed_01,WoodenTable_03,brass_pot_02,carved_wooden_plate,ceramic_pot,jug_01,large_castle_door,"
                 "painted_wooden_bench,treasure_chest,wicker_basket_01,wooden_axe,wooden_barrels_01,wooden_bowl_01,"
                 "wooden_bowl_02,wooden_broom,wooden_bucket_01,wooden_bucket_02,wooden_candlestick,wooden_crate_01,"
                 "wooden_crate_02,wooden_cutting_board,wooden_lantern_01,wooden_spoon,wooden_stool_01,wooden_stool_02")
ASSETS_TEX = ("cobblestone_square,medieval_blocks_02,medieval_wall_01,medieval_wood,old_wooden_floor_01,roof_slates_02,"
              "rustic_stone_wall,thatch_roof_angled,white_rough_plaster,yellow_plaster")

def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    dst = os.path.abspath(sys.argv[1]); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(SKILL, "scripts")):
        if (f.endswith(".py") or f.endswith(".sh")) and f != "new_project.py":
            shutil.copy2(os.path.join(SKILL, "scripts", f), dst)
    for d in ("mocap", "sfx", "tex"):
        shutil.copytree(os.path.join(SKILL, "template", d), os.path.join(dst, d), dirs_exist_ok=True)
    for d in ("voice", "renders", "out", "modal_src", "assets"):
        os.makedirs(os.path.join(dst, d), exist_ok=True)
    shutil.copy2(os.path.join(dst, "render_frames_gpu.py"), os.path.join(dst, "modal_src"))
    print("project folder ->", dst)
    if "--no-assets" not in sys.argv:
        print("downloading Poly Haven props + textures (CC0) ...")
        subprocess.run([sys.executable, "fetch_polyhaven.py", ASSETS_MODELS, ASSETS_TEX], cwd=dst, check=True)
    print("next: python check_setup.py   (inside the project folder)")

if __name__ == "__main__":
    main()
