// The burger quest. The power is out when the game starts, and there is no switch to pull: only Randy can fix it.
// Four different cheeseburgers are waiting from the first round, each in another area. Take them to the locked trailer on
// Low Rent Lane. Randy eats them and turns the power on: perks, Pack-a-Punch, traps, the lander, everything.
// You never need more than five doors to find all four and reach him. tools/layout.py works out which sets of areas allow
// that, and puts each one in the map as a "burger_plan". Every game uses one of them.
// In co-op the burgers are shared: anyone can find one, and anyone can hand them over.

#using scripts\codescripts\struct;

#using scripts\shared\array_shared;
#using scripts\shared\flag_shared;
#using scripts\shared\util_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;
#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_zm_perks;
#using scripts\zm\_zm_power;
#using scripts\zm\_zm_utility;

#using scripts\zm\dea_button;

#namespace dea_burgers;

#precache( "model", "dea_cheeseburger" );
#precache( "fx", "zombie/fx_powerup_on_green_zmb" );

#define BURGERS_NEEDED 4

function start()
{
	level._effect[ "burger_glow" ] = "zombie/fx_powerup_on_green_zmb";
	level.burgers_found = 0;	// picked up so far, by anybody
	level.burgers_eaten = 0;	// handed over so far
	level.burgers_out = [];		// the ones still waiting somewhere

	hide_burgers();
	level thread randy();
}

// Four areas that work together, and one of the hiding places in each
function hide_burgers()
{
	kinds = [];
	kinds[ 0 ] = "plain cheeseburger";
	kinds[ 1 ] = "double cheeseburger";
	kinds[ 2 ] = "bacon cheeseburger";
	kinds[ 3 ] = "cheeseburger with everything";

	plan = array::random( struct::get_array( "burger_plan", "targetname" ) );
	areas = StrTok( plan.script_noteworthy, " " );
	spots = array::randomize( struct::get_array( "burger_spot", "targetname" ) );

	foreach ( area in areas )
	{
		foreach ( spot in spots )
		{
			if ( spot.script_noteworthy == area )
			{
				n = level.burgers_out.size;
				level.burgers_out[ n ] = spot;
				spot.waiting = true;
				spot thread burger( kinds[ n ], 1.3 + 0.2 * n );
				break;
			}
		}
	}
}

function randy()
{
	spot = struct::get( "burger_door", "targetname" );
	trig = dea_button::make( spot.origin, 88 );
	trig SetHintString( randy_wants() );
	trig thread dea_button::also_by_hand( 88 );
	trig thread keep_hint_current();

	level thread tell_everyone();

	while ( level.burgers_eaten < BURGERS_NEEDED )
	{
		trig waittill( "trigger", player );

		if ( !zm_utility::is_player_valid( player ) || player zm_utility::in_revive_trigger() )
		{
			continue;
		}

		if ( level.burgers_found <= level.burgers_eaten )
		{
			IPrintLnBold( "^3Randy:^7 No burgers, no power. That's just how electricity works" );
			wait 2;
			continue;
		}

		level.burgers_eaten = level.burgers_found;
		trig SetHintString( randy_wants() );
		zm_utility::play_sound_at_pos( "purchase", trig.origin );

		if ( level.burgers_eaten < BURGERS_NEEDED )
		{
			IPrintLnBold( "^3Randy:^7 That's " + level.burgers_eaten + ". I can't do wiring on half a lunch" );
			wait 2;
		}
	}

	trig notify( "fed" );
	trig SetHintString( "" );
	IPrintLnBold( "^3Randy:^7 Four. That's a balanced meal" );
	wait 3;
	IPrintLnBold( "^3Randy:^7 Okay, stand back. I'm pretty sure it's the red one" );
	wait 2.5;

	power_on( spot );
	trig Delete();
}

// What the stock power switch does when somebody pulls it
function power_on( spot )
{
	level thread zm_perks::perk_unpause_all_perks();

	PlayFX( level._effect[ "switch_sparks" ], spot.origin + ( 0, 0, 72 ) );
	PlaySoundAtPosition( "zmb_turn_on", spot.origin );
	Earthquake( 0.3, 1.2, spot.origin, 700 );

	level zm_power::turn_power_on_and_open_doors();

	IPrintLnBold( "The power is on" );
}

// Said once, when the first round begins
function tell_everyone()
{
	level flag::wait_till( "start_zombie_round_logic" );
	wait 7;
	IPrintLnBold( "The power is out, and only Randy can fix it. He wants four cheeseburgers" );
	wait 5;
	IPrintLnBold( "Look around " + where_to_look() );
}

// The areas that still have a burger in them, as in "Trailer Row, the Dump and the docks"
function where_to_look()
{
	names = [];

	foreach ( spot in level.burgers_out )
	{
		if ( IS_TRUE( spot.waiting ) )
		{
			names[ names.size ] = spot.script_string;
		}
	}

	text = "";

	for ( i = 0; i < names.size; i++ )
	{
		if ( i > 0 )
		{
			text += ( i == names.size - 1 ? " and " : ", " );
		}

		text += names[ i ];
	}

	return text;
}

function randy_wants()
{
	carrying = level.burgers_found - level.burgers_eaten;

	if ( carrying > 0 )
	{
		return "Hold ^3[{+activate}]^7 to give Randy " + carrying + " cheeseburger" + ( carrying > 1 ? "s" : "" );
	}

	return "Randy wants " + ( BURGERS_NEEDED - level.burgers_eaten ) + " more. Look around " + where_to_look();
}

// self = the trigger at his door
function keep_hint_current()
{
	self endon( "fed" );
	self endon( "death" );

	while ( true )
	{
		level waittill( "burger_found" );
		self SetHintString( randy_wants() );
	}
}

// self = a hiding place
function burger( kind, size )
{
	model = util::spawn_model( "dea_cheeseburger", self.origin, self.angles );
	model SetScale( size );

	// A soft green glow, the same as the power-ups have, so it's easier to spot from across a yard
	level flag::wait_till( "start_zombie_round_logic" );
	glow = util::spawn_model( "tag_origin", self.origin + ( 0, 0, 5 ), ( 0, 0, 0 ) );
	PlayFXOnTag( level._effect[ "burger_glow" ], glow, "tag_origin" );

	// The button hangs over the closest spot where somebody can stand, not over the burger, which is often on a table
	reach = struct::get( self.target, "targetname" );
	trig = dea_button::make( reach.origin, 88 );
	trig SetHintString( "Hold ^3[{+activate}]^7 to take the " + kind );
	trig thread dea_button::also_by_hand( 88 );

	while ( true )
	{
		trig waittill( "trigger", player );

		if ( zm_utility::is_player_valid( player ) && !player zm_utility::in_revive_trigger() )
		{
			break;
		}
	}

	self.waiting = false;
	level.burgers_found++;
	level notify( "burger_found" );
	zm_utility::play_sound_at_pos( "purchase", self.origin );

	trig Delete();
	glow Delete();
	model Delete();

	left = BURGERS_NEEDED - level.burgers_found;

	if ( left > 0 )
	{
		IPrintLnBold( "Found the " + kind + ". " + left + " to go: look around " + where_to_look() );
	}
	else
	{
		IPrintLnBold( "That's all four. Take them to Randy, on Low Rent Lane" );
	}
}
