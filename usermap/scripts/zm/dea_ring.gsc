// The time-out. Pay at the mattress ring, and for a minute nothing can touch anybody standing in it.
// The ropes close, zombies in the ring go down for the count, and the rest crowd round outside and wait.
// Leave the ring and you're on your own again. In co-op, everyone in the ring is covered by one payment.

#using scripts\codescripts\struct;

#using scripts\shared\laststand_shared;
#using scripts\shared\util_shared;
#using scripts\shared\ai\zombie_utility;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;
#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_zm_audio;
#using scripts\zm\_zm_score;
#using scripts\zm\_zm_utility;

#namespace dea_ring;

#define TIME_OUT_COST 2000
#define TIME_OUT_SECONDS 60
#define TIME_OUT_REST 120	// seconds before it can be bought again
#define RING_HALF 126		// from the middle of the ring to its ropes

function start()
{
	level.ring_center = struct::get( "ring_center", "targetname" );
	level.ring_on = false;

	set_ropes( false );
	level thread think();
}

function think()
{
	trig = Spawn( "trigger_radius_use", level.ring_center.origin, 0, 116, 90 );
	trig TriggerIgnoreTeam();
	trig SetCursorHint( "HINT_NOICON" );

	while ( true )
	{
		trig SetHintString( "Hold ^3[{+activate}]^7 for a time-out. " + TIME_OUT_SECONDS + " seconds, and nothing can touch you [Cost: " + TIME_OUT_COST + "]" );
		trig waittill( "trigger", player );

		if ( !zm_utility::is_player_valid( player ) || player zm_utility::in_revive_trigger() || IS_DRINKING( player.is_drinking ) )
		{
			continue;
		}

		if ( !player zm_score::can_player_purchase( TIME_OUT_COST ) )
		{
			zm_utility::play_sound_at_pos( "no_purchase", trig.origin );
			player zm_audio::create_and_play_dialog( "general", "outofmoney" );
			wait 0.5;
			continue;
		}

		player zm_score::minus_to_player_score( TIME_OUT_COST );
		zm_utility::play_sound_at_pos( "purchase", trig.origin );
		trig SetHintString( "" );

		time_out();

		trig SetHintString( "The ref is on his break. Come back in a couple of minutes" );
		wait TIME_OUT_REST;
	}
}

function time_out()
{
	level.ring_on = true;
	PlaySoundAtPosition( "zmb_trap_ready", level.ring_center.origin );
	IPrintLnBold( "Time-out! Stay in the ring" );

	foreach ( zombie in zombie_utility::get_round_enemy_array() )
	{
		if ( isdefined( zombie ) && IsAlive( zombie ) && zombie in_ring() )
		{
			zombie DoDamage( zombie.health + 100, zombie.origin );
		}
	}

	set_ropes( true );
	crowd = gather_crowd();

	foreach ( player in GetPlayers() )
	{
		player thread cover();
	}

	for ( left = TIME_OUT_SECONDS; left > 0; left-- )
	{
		if ( left == 10 )
		{
			IPrintLnBold( "Ten seconds" );
		}

		// Only hold the crowd while there's nobody outside for them to chase
		free = everyone_is_covered();

		foreach ( spot in crowd )
		{
			spot.poi_active = free;
		}

		wait 1;
	}

	level.ring_on = false;
	IPrintLnBold( "Time's up!" );
	PlaySoundAtPosition( "zmb_trap_ready", level.ring_center.origin );
	set_ropes( false );

	foreach ( spot in crowd )
	{
		spot zm_utility::deactivate_zombie_point_of_interest();
		spot Delete();
	}
}

// The gaps in the ropes at the top of each set of steps
function set_ropes( b_closed )
{
	foreach ( rope in GetEntArray( "ring_rope", "targetname" ) )
	{
		if ( b_closed )
		{
			rope Solid();
			rope DisconnectPaths();
		}
		else
		{
			rope NotSolid();
			rope ConnectPaths();
		}
	}
}

// self = a player or a zombie
function in_ring()
{
	away = self.origin - level.ring_center.origin;
	return Abs( away[ 0 ] ) < RING_HALF && Abs( away[ 1 ] ) < RING_HALF && away[ 2 ] > -12;
}

// self = a player. Covered while in the ring, and not a moment longer
function cover()
{
	self endon( "disconnect" );

	covered = false;

	while ( level.ring_on )
	{
		now = IsAlive( self ) && self in_ring() && !self laststand::player_is_in_laststand();

		if ( now != covered )
		{
			covered = now;
			self set_covered( covered );
		}

		wait 0.1;
	}

	if ( covered )
	{
		self set_covered( false );
	}
}

function set_covered( b_on )
{
	if ( b_on )
	{
		self EnableInvulnerability();
		self zm_utility::increment_ignoreme();
	}
	else
	{
		self DisableInvulnerability();
		self zm_utility::decrement_ignoreme();
	}
}

function everyone_is_covered()
{
	foreach ( player in GetPlayers() )
	{
		if ( zm_utility::is_player_valid( player, true ) )	// true: skip players that zombies are ignoring
		{
			return false;
		}
	}

	return true;
}

// With nobody to chase, zombies stand where they are. These give them somewhere to go: round the ropes
function gather_crowd()
{
	crowd = [];

	foreach ( place in struct::get_array( "ring_crowd", "targetname" ) )
	{
		spot = Spawn( "script_origin", place.origin );
		spot zm_utility::create_zombie_point_of_interest( 1536, 32, 10000, false );
		spot thread zm_utility::create_zombie_point_of_interest_attractor_positions( 4, 45 );
		crowd[ crowd.size ] = spot;
	}

	return crowd;
}
