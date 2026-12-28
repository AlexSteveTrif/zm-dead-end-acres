// The burger quest. The power alone doesn't start Pack-a-Punch any more: it also needs a fuse.
// Once the power is on, four cheeseburgers turn up around the park. Bring them to the locked trailer on
// Low Rent Lane. Wattie eats them, puts the fuse in, and both Pack-a-Punch machines start.
// In co-op the burgers are shared: anyone can find one, and anyone can hand them over.

#using scripts\codescripts\struct;

#using scripts\shared\array_shared;
#using scripts\shared\flag_shared;
#using scripts\shared\util_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;
#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_zm_pack_a_punch_util;
#using scripts\zm\_zm_power;
#using scripts\zm\_zm_utility;

#namespace dea_burgers;

#precache( "model", "dea_burger" );

#define BURGERS_NEEDED 4

function start()
{
	level.burgers_found = 0;	// picked up so far, by anybody
	level.burgers_eaten = 0;	// handed over so far

	level thread hold_back_pack_a_punch();
	level thread wattie();
}

// The main switch skips anything marked as local power only, so this keeps it off both machines
function hold_back_pack_a_punch()
{
	level flag::wait_till( "start_zombie_round_logic" );

	foreach ( trig in zm_pap_util::get_triggers() )
	{
		trig.powered.power_sources = LOCAL_POWER_ONLY;
	}

	level flag::wait_till( "power_on" );

	foreach ( trig in zm_pap_util::get_triggers() )
	{
		trig SetHintString( "No fuse. A man on Low Rent Lane has the last one" );
	}
}

function wattie()
{
	spot = struct::get( "burger_door", "targetname" );
	trig = Spawn( "trigger_radius_use", spot.origin, 0, 88, 96 );
	trig TriggerIgnoreTeam();
	trig SetCursorHint( "HINT_NOICON" );
	trig SetHintString( "Locked. Somebody in there is snoring" );

	level flag::wait_till( "power_on" );

	level hide_burgers();
	trig SetHintString( wattie_wants() );
	trig thread keep_hint_current();

	wait 5;
	IPrintLnBold( "The power is on, but Pack-a-Punch needs a fuse" );
	wait 4;
	IPrintLnBold( "Wattie has the last one. He'll trade it for four cheeseburgers" );

	while ( level.burgers_eaten < BURGERS_NEEDED )
	{
		trig waittill( "trigger", player );

		if ( !zm_utility::is_player_valid( player ) || player zm_utility::in_revive_trigger() )
		{
			continue;
		}

		if ( level.burgers_found <= level.burgers_eaten )
		{
			IPrintLnBold( "^3Wattie:^7 I don't smell a burger" );
			wait 2;
			continue;
		}

		level.burgers_eaten = level.burgers_found;
		trig SetHintString( wattie_wants() );
		zm_utility::play_sound_at_pos( "purchase", trig.origin );

		if ( level.burgers_eaten < BURGERS_NEEDED )
		{
			IPrintLnBold( "^3Wattie:^7 That's " + level.burgers_eaten + ". I said four" );
			wait 2;
		}
	}

	trig notify( "fed" );
	trig SetHintString( "" );
	IPrintLnBold( "^3Wattie:^7 That's a good burger. That's four good burgers" );
	wait 3;
	IPrintLnBold( "^3Wattie:^7 All right. Mind your fingers" );
	wait 2;

	PlayFX( level._effect[ "switch_sparks" ], spot.origin + ( 0, 0, 72 ) );
	PlaySoundAtPosition( "zmb_turn_on", spot.origin );

	foreach ( pap in zm_pap_util::get_triggers() )
	{
		pap.powered zm_power::change_power( 1, pap.origin, 64 );
	}

	wait 1;
	IPrintLnBold( "Pack-a-Punch is on" );
	trig Delete();
}

function wattie_wants()
{
	carrying = level.burgers_found - level.burgers_eaten;

	if ( carrying > 0 )
	{
		return "Hold ^3[{+activate}]^7 to hand over " + carrying + " cheeseburger" + ( carrying > 1 ? "s" : "" );
	}

	return "Wattie wants " + ( BURGERS_NEEDED - level.burgers_eaten ) + " more. Look around the park";
}

// self = the trigger at his door
function keep_hint_current()
{
	self endon( "fed" );
	self endon( "death" );

	while ( true )
	{
		level waittill( "burger_found" );
		self SetHintString( wattie_wants() );
	}
}

// Pick the hiding places. There are more than four, and no two in the same area, so every game is a different search
function hide_burgers()
{
	spots = array::randomize( struct::get_array( "burger_spot", "targetname" ) );
	used = [];

	foreach ( spot in spots )
	{
		if ( used.size >= BURGERS_NEEDED )
		{
			break;
		}

		if ( isdefined( used[ spot.script_noteworthy ] ) )
		{
			continue;
		}

		used[ spot.script_noteworthy ] = true;
		spot thread burger();
	}
}

// self = a hiding place
function burger()
{
	model = util::spawn_model( "dea_burger", self.origin, self.angles );
	model SetScale( 1.5 );

	// The trigger starts below the burger, so it works from the floor as well as from beside a table
	trig = Spawn( "trigger_radius_use", self.origin - ( 0, 0, 44 ), 0, 64, 110 );
	trig TriggerIgnoreTeam();
	trig SetCursorHint( "HINT_NOICON" );
	trig SetHintString( "Hold ^3[{+activate}]^7 to take the cheeseburger" );

	while ( true )
	{
		trig waittill( "trigger", player );

		if ( zm_utility::is_player_valid( player ) && !player zm_utility::in_revive_trigger() )
		{
			break;
		}
	}

	level.burgers_found++;
	level notify( "burger_found" );
	zm_utility::play_sound_at_pos( "purchase", self.origin );

	left = BURGERS_NEEDED - level.burgers_found;

	if ( left > 0 )
	{
		IPrintLnBold( "Cheeseburger found. " + left + " to go" );
	}
	else
	{
		IPrintLnBold( "That's all four. Take them to Wattie, on Low Rent Lane" );
	}

	trig Delete();
	model Delete();
}
