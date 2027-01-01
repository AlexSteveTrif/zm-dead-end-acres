#using scripts\codescripts\struct;

#using scripts\shared\array_shared;
#using scripts\shared\callbacks_shared;
#using scripts\shared\clientfield_shared;
#using scripts\shared\compass;
#using scripts\shared\exploder_shared;
#using scripts\shared\flag_shared;
#using scripts\shared\laststand_shared;
#using scripts\shared\math_shared;
#using scripts\shared\scene_shared;
#using scripts\shared\util_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;

#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_load;
#using scripts\zm\_zm;
#using scripts\zm\_zm_audio;
#using scripts\zm\_zm_powerups;
#using scripts\zm\_zm_utility;
#using scripts\zm\_zm_weapons;
#using scripts\zm\_zm_zonemgr;

#using scripts\shared\ai\zombie_utility;

//Perks
#using scripts\zm\_zm_pack_a_punch;
#using scripts\zm\_zm_pack_a_punch_util;
#using scripts\zm\_zm_perk_additionalprimaryweapon;
#using scripts\zm\_zm_perk_doubletap2;
#using scripts\zm\_zm_perk_deadshot;
#using scripts\zm\_zm_perk_juggernaut;
#using scripts\zm\_zm_perk_quick_revive;
#using scripts\zm\_zm_perk_sleight_of_hand;
#using scripts\zm\_zm_perk_staminup;

//Powerups
#using scripts\zm\_zm_powerup_double_points;
#using scripts\zm\_zm_powerup_carpenter;
#using scripts\zm\_zm_powerup_fire_sale;
#using scripts\zm\_zm_powerup_free_perk;
#using scripts\zm\_zm_powerup_full_ammo;
#using scripts\zm\_zm_powerup_insta_kill;
#using scripts\zm\_zm_powerup_nuke;
//#using scripts\zm\_zm_powerup_weapon_minigun;

//Traps
#using scripts\zm\_zm_trap_electric;
#using scripts\zm\_zm_trap_fire;

#using scripts\zm\zm_usermap;

//Ours
#using scripts\zm\dea_burgers;
#using scripts\zm\dea_campers;
#using scripts\zm\dea_lander;
#using scripts\zm\dea_novels;
#using scripts\zm\dea_pack;
#using scripts\zm\dea_rink;
#using scripts\zm\dea_ring;
#using scripts\zm\dea_snacks;
#using scripts\zm\dea_tv;

//*****************************************************************************
// MAIN
//*****************************************************************************

function main()
{
	// The template has no dogs in it, so its first dog round would never end
	level.dog_rounds_allowed = false;

	zm_usermap::main();
	
	level._zombie_custom_add_weapons =&custom_add_weapons;
	
	//Setup the levels Zombie Zone Volumes
	level.zones = [];
	level.zone_manager_init_func =&usermap_test_zone_init;
	init_zones[0] = "start_zone";
	level thread zm_zonemgr::manage_zones( init_zones );

	level.pathdist_type = PATHDIST_ORIGINAL;

	level thread dea_burgers::start();	// four cheeseburgers for Randy, who turns the power on
	level thread dea_ring::start();		// a time-out in the mattress ring
	level thread dea_lander::start();	// the ride between the campground and the power yard
	level thread dea_pack::start();		// one Pack-a-Punch, somewhere else every round
	level thread dea_rink::start();		// slippery ice
	level thread dea_snacks::start();	// snack machines
	level thread dea_novels::start();	// twenty novels, and what's behind a bookcase. It's a secret
	level thread dea_tv::start();		// our own clips on the TV in Julian's
	level thread dea_campers::start();	// zombies dig in under shut gates, and come up behind anybody who sits still
}

function usermap_test_zone_init()
{
	level flag::init( "always_on" );
	level flag::set( "always_on" );

	// Buying a door joins the two areas on either side of it, so zombies can come from both
	zm_zonemgr::add_adjacent_zone( "start_zone", "row_zone", "door_1_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "office_zone", "door_2_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "gate_zone", "door_3_open" );
	zm_zonemgr::add_adjacent_zone( "gate_zone", "field_zone", "door_4_open" );
	zm_zonemgr::add_adjacent_zone( "row_zone", "field_zone", "door_5_open" );
	zm_zonemgr::add_adjacent_zone( "row_zone", "dump_zone", "door_6_open" );
	zm_zonemgr::add_adjacent_zone( "field_zone", "lane_zone", "door_7_open" );
	zm_zonemgr::add_adjacent_zone( "office_zone", "docks_zone", "door_8_open" );
	zm_zonemgr::add_adjacent_zone( "docks_zone", "row_zone", "door_9_open" );
	zm_zonemgr::add_adjacent_zone( "gate_zone", "office_zone", "door_10_open" );
	zm_zonemgr::add_adjacent_zone( "dump_zone", "still_zone", "door_11_open" );
	zm_zonemgr::add_adjacent_zone( "gate_zone", "camp_zone", "door_12_open" );
	zm_zonemgr::add_adjacent_zone( "camp_zone", "office_zone", "door_13_open" );
	zm_zonemgr::add_adjacent_zone( "row_zone", "still_zone", "door_14_open" );
	zm_zonemgr::add_adjacent_zone( "lane_zone", "dump_zone", "door_15_open" );
}	

function custom_add_weapons()
{
	zm_weapons::load_weapon_spec_from_table("gamedata/weapons/zm/zm_levelcommon_weapons.csv", 1);
}

